"""Command line: morning (say your rule), replay (past trades), watch (demo a day), serve (call screen)."""
from __future__ import annotations

import argparse
import json
import shutil
import subprocess
import sys
import time as clock
from datetime import date, time
from decimal import Decimal, InvalidOperation
from pathlib import Path

from .engine import Rules, build_trades, read_tradebook, replay
from .app import serve
from .sarvam import SarvamError, hear, speak, understand

HOME = Path(".circuit")


def amount(text: str) -> Decimal:
    try:
        value = Decimal(text)
    except InvalidOperation:
        value = Decimal("NaN")
    if not value.is_finite():
        raise argparse.ArgumentTypeError(f"not an amount: {text}")
    return value


def rupees(x: Decimal) -> str:
    return f"{'-' if x < 0 else ''}₹{abs(x):,.0f}"


def play(path: Path) -> None:
    for cmd in (["afplay"], ["ffplay", "-nodisp", "-autoexit", "-loglevel", "quiet"],
                ["mpv", "--really-quiet"]):
        if shutil.which(cmd[0]):
            subprocess.run([*cmd, str(path)], check=False)
            return
    print(f"   (no audio player found, open {path})")


def morning(a) -> None:
    text = hear(a.audio)
    print("You said:", text)
    rules, _ = understand(text)
    print(rules.spoken())
    HOME.mkdir(exist_ok=True)
    try:
        play(speak(rules.spoken_hi(), HOME / "readback.wav", a.speaker))
    except SarvamError as e:
        print("Read-back voice skipped:", e)
    if input("Sahi hai? (y/n) ").strip().lower() != "y":
        sys.exit("Not saved. Record it again.")
    recording = HOME / ("morning" + a.audio.suffix)
    shutil.copyfile(a.audio, recording)
    (HOME / "today.json").write_text(json.dumps({
        "day": date.today().isoformat(), "said": text, "recording": str(recording),
        "max_losses": rules.max_losses, "max_trades": rules.max_trades,
        "max_daily_loss": None if rules.max_daily_loss is None else str(rules.max_daily_loss),
        "stop_time": rules.stop_time and rules.stop_time.isoformat("minutes"),
    }, ensure_ascii=False, indent=2), encoding="utf-8")
    print("Saved. Main jaag raha hoon.")


def get_rules(a) -> tuple[Rules, Path | None]:
    if any(v is not None for v in (a.losses, a.max_loss, a.max_trades, a.stop_time)):
        return Rules(a.losses, a.max_loss, a.max_trades, a.stop_time), None
    saved = HOME / "today.json"
    if not saved.exists():
        sys.exit("No rule yet. Run 'morning', or pass one, such as --losses 2")
    d = json.loads(saved.read_text(encoding="utf-8"))
    print(f"Using the rule you spoke on {d['day']}.")
    return Rules(d["max_losses"], d["max_daily_loss"] and Decimal(d["max_daily_loss"]),
                 d["max_trades"], d["stop_time"] and time.fromisoformat(d["stop_time"])), Path(d["recording"])


def do_replay(a) -> None:
    rules, _ = get_rules(a)
    book = build_trades(read_tradebook(a.csv))
    days = replay(book, rules)
    if not days:
        sys.exit("No completed same-day trades in this file.")
    print(rules.spoken(), "\n")
    print(f"{'Day':<12}{'Day result':>12}{'Late trades':>13}{'Their result':>14}  Limit hit")
    for d in days:
        why = f"{d.stopped_at:%H:%M}, {d.reason}" if d.stopped_at else "not hit"
        extra = f" (+{d.added_after} add-ons to open trades)" if d.added_after else ""
        print(f"{d.day!s:<12}{rupees(d.actual):>12}{len(d.after_stop):>13}"
              f"{rupees(d.after_stop_pnl):>14}  {why}{extra}")
    late = sum(len(d.after_stop) for d in days)
    print(f"\nYou went past your own limit on {sum(d.broken for d in days)} of {len(days)} days.")
    print(f"Trades opened after your limit: {late}. Their combined result: "
          f"{rupees(sum(d.after_stop_pnl for d in days))}, before charges.")
    if any(d.added_after for d in days):
        print("Add-ons to open trades are counted, but their rupee effect is not in that figure.")
    if book.overnight:
        print(f"Left out: {len(book.overnight)} trades held overnight.")
    if book.still_open:
        print("Left out, no closing trade in file:", ", ".join(book.still_open))
    print("This looks at the past only. It is not investment advice or a promise of results.")


def do_watch(a) -> None:
    rules, recording = get_rules(a)
    recording = a.recording or recording
    days = {d.day: d for d in replay(build_trades(read_tradebook(a.csv)), rules)}
    if a.day not in days:
        sys.exit("No trades that day. Try: " + ", ".join(map(str, days)))
    d = days[a.day]
    print(f"DEMO: replaying {a.day}. {rules.spoken()}\n")

    # Each event is (time, order, text, sound the alarm?)
    events = []
    for t in d.trades:
        late = t in d.after_stop
        events.append((t.opened, 2, f"Opened {t.symbol}", late))
        events.append((t.closed, 0, f"Closed {t.symbol}  {rupees(t.pnl)}", False))
    if d.stopped_at:
        events.append((d.stopped_at, 1, f"CIRCUIT LAG GAYA! Your rule says stop: {d.reason}", True))
    for at, _, text, alarm in sorted(events, key=lambda e: e[:2]):
        clock.sleep(a.speed)
        print(f"{at:%H:%M}  {text}{'  << your own rule is broken' if alarm and 'Opened' in text else ''}")
        if alarm:
            print("   Playing your own voice from this morning...")
            if recording and recording.exists():
                play(recording)
            else:
                print("   (no recording yet, run 'morning' or pass --recording)")
    print(f"\nDay ended {rupees(d.actual)}. Trades after your limit: {rupees(d.after_stop_pnl)}, before charges.")


def main() -> None:
    p = argparse.ArgumentParser(prog="apna_circuit")
    sub = p.add_subparsers(required=True)

    m = sub.add_parser("morning", help="say today's rule")
    m.add_argument("audio", type=Path, help="recording of up to 30 seconds")
    m.add_argument("--speaker", help="Bulbul v4 Flash voice name")
    m.set_defaults(run=morning)

    shared = argparse.ArgumentParser(add_help=False)
    shared.add_argument("csv", type=Path)
    shared.add_argument("--losses", type=int)
    shared.add_argument("--max-loss", type=amount)
    shared.add_argument("--max-trades", type=int)
    shared.add_argument("--stop-time", type=time.fromisoformat, help="HH:MM")

    r = sub.add_parser("replay", parents=[shared], help="test your rule on past trades")
    r.set_defaults(run=do_replay)
    w = sub.add_parser("watch", parents=[shared], help="demo one day with the alarm")
    w.add_argument("--day", type=date.fromisoformat, required=True)
    w.add_argument("--recording", type=Path)
    w.add_argument("--speed", type=float, default=0.8, help="seconds between events")
    w.set_defaults(run=do_watch)

    v = sub.add_parser("serve", help="open the call screen in a browser")
    v.add_argument("--port", type=int, default=8000)
    v.set_defaults(run=lambda a: serve(a.port))

    a = p.parse_args()
    try:
        a.run(a)
    except (SarvamError, ValueError, OSError) as e:
        sys.exit(f"Error: {e}")


if __name__ == "__main__":
    main()
