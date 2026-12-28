"""What would my own limit have kept? Past trades in, rupees out.

Trades are said, typed, or read from a tradebook file. Sarvam only turns speech and words into amounts.
Every number shown comes from engine.py. Wins after the limit are counted too, so the answer can also be that stopping would have cost money.
"""
from __future__ import annotations

import io
import re
from datetime import date, datetime, time, timedelta
from decimal import Decimal

from . import check, told
from .engine import Book, Rules, Trade, build_trades, read_tradebook, replay

LIMITS = (1, 2, 3, 4, 5)
MOST, DAYS = 5000, 260                                    # rows in one file, and trading days shown
SIGNED = re.compile(r"[+\-\u2212\u2013]\s?₹?\s?\d+(?:,\d{2,3})*(?!\d|[,.]\d)")
WORDS_DOWN = "Abhi awaaz aur shabd nahi samajh paaye. Rakam aise likhiye: -600 +900 -1200."
BAD_FILE = "Yeh file nahi padhi gayi. Zerodha Console ki tradebook CSV daaliye."


def _day(amounts: list[int]) -> Book:
    """One day from amounts in the order they happened."""
    start = datetime.combine(date(2026, 1, 1), time(9, 20))
    return Book([Trade("", start + timedelta(minutes=10 * i), start + timedelta(minutes=10 * i + 5), Decimal(a)) for i, a in enumerate(amounts)])


def result(book: Book, dated: bool = True) -> dict:
    """For each limit of 1 to 5 losing trades: every day as it was, and what came after the limit."""
    by = {}
    for n in LIMITS:
        days = replay(book, Rules(max_losses=n))
        by[n] = {"days": [{"day": str(d.day) if dated else "", "all": round(d.actual), "after": round(d.after_stop_pnl), "late": len(d.after_stop), "adds": d.added_after, "hit": d.stopped_at is not None} for d in days[-DAYS:]],
                 "all": round(sum((d.actual for d in days), Decimal(0))), "after": round(sum((d.after_stop_pnl for d in days), Decimal(0))),
                 "late": sum(len(d.after_stop) for d in days), "adds": sum(d.added_after for d in days), "broken": sum(bool(d.after_stop) for d in days), "hit": sum(d.stopped_at is not None for d in days), "of": len(days)}
    return {"by": by, "trades": len(book.trades), "left_out": len(book.overnight) + len(book.still_open)}


HURRY = timedelta(minutes=15)


def hurry(book: Book) -> dict:
    """Trades opened within 15 minutes of a losing trade being closed, next to all the others. A trade counts as rushed only if the last one
    closed before it, on the same day, was a loss. Wins are counted too, so rushing can also come out ahead."""
    fast, rest = [], []
    for t in book.trades:
        before = [x for x in book.trades if x is not t and x.closed <= t.opened and (x.opened < t.opened or x.closed < t.opened) and x.closed.date() == t.opened.date()]
        last = max((x.closed for x in before), default=None)
        lost = last is not None and any(x.pnl < 0 for x in before if x.closed == last)
        (fast if lost and t.opened - last <= HURRY else rest).append(t.pnl)
    total = lambda a: round(sum(a, Decimal(0)))
    return {"lost": sum(t.pnl < 0 for t in book.trades), "fast": len(fast), "fast_sum": total(fast), "fast_lost": sum(x < 0 for x in fast), "rest": len(rest), "rest_sum": total(rest)}


def from_amounts(text: str) -> dict:
    each = [x for x in text.split(",") if x]
    if len(each) > 40:
        raise ValueError("Ek din ke 40 trade tak likhiye.")
    if not each or not all(re.fullmatch(r"0|-?[1-9]\d{0,6}", a) for a in each):
        raise ValueError("Rakam poore rupaye mein likhiye, 1 se 99,99,999 tak.")
    amounts = [int(a) for a in each]
    return {"amounts": amounts, "missing": 0, **result(_day(amounts), dated=False)}


def signed(text: str) -> list[int]:
    """"-600 +900 -1,200": already clear, so no AI is asked."""
    found = SIGNED.findall(text)
    if not found or SIGNED.sub("", text).strip(" ,;.\n₹"):
        return []
    return [int(re.sub(r"[^\d]", "", x)) * (1 if x[0] == "+" else -1) for x in found]


def from_words(text: str, online: bool, run) -> dict:
    """Amounts from one spoken or typed line. They are shown first, so the person can correct them."""
    plain = signed(text)
    if plain:
        return {"said": text, "ai": False, **from_amounts(",".join(map(str, plain)))}
    d = told.take(text, online, run, any_day=True)
    if d["care"]:
        return {"care": True, "ai": online}
    if d.get("down") and not d["trades"]:                          # Sarvam did not answer. The words were fine
        raise ValueError(WORDS_DOWN)
    out = {"said": check.personal(text), "ai": online, "amounts": d["trades"], "missing": d["missing"]}
    return {**out, **result(_day(d["trades"]), dated=False)} if d["trades"] else out


def from_file(text: str) -> dict:
    if len(text) > 900_000 or text.count("\n") > MOST + 1:
        raise ValueError("Yeh file bahut badi hai. Ek mahine ki tradebook daaliye.")
    try:
        book = build_trades(read_tradebook(io.StringIO(text)))
    except (ValueError, KeyError) as e:
        print("Tradebook:", type(e).__name__)              # never a line from the file
        raise ValueError(BAD_FILE) from None
    if not book.trades:
        raise ValueError("Is file mein ek hi din mein khule aur band hue trade nahi mile.")
    return {**result(book), "hurry": hurry(book)}
