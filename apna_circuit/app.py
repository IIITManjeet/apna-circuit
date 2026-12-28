"""Local web server: morning promise, practice market, the live call, the lock.

The Sarvam key never reaches the browser. Nothing the call hears can change the lock.
"""
from __future__ import annotations

import os
import base64
import contextvars
import json
import random
import threading
import time as clock
from concurrent.futures import ThreadPoolExecutor
from datetime import date, datetime, time, timedelta
from decimal import Decimal
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlparse

from . import check, limit, news, notes, talk
from .day import Day, Log, PracticeBroker, Refused, to_json
from .engine import Rules
from .sarvam import Despair, LANGS, VOICES, WOMEN, WORKED, SarvamError, api_key, danger, hear_bytes, sort_answer, in_english, speak_as, speak_b64, speak_fixed, understand

HERE = Path(__file__).parent
MAX_BODY = 5_000_000
LOT = 65                        # one NIFTY lot since the January 2026 contracts
DANGER = 0.5                    # a false alarm only shows a helpline, so this leans towards caring
PAGES = {"/": "home.html", "/learn": "learn.html", "/notes": "notes.html", "/check": "check.html", "/profile": "profile.html", "/community": "community.html", "/broker": "broker.html", "/limit": "limit.html", "/app": "page.html"}
STATIC = {".css": "text/css; charset=utf-8", ".jpg": "image/jpeg", ".webp": "image/webp", ".svg": "image/svg+xml", ".mp3": "audio/mpeg", ".woff2": "font/woff2", ".js": "text/javascript; charset=utf-8"}
KIND_OF = {"webm": "webm", "mp4": "m4a", "ogg": "ogg", "wav": "wav"}
KINDS = {"webm": "audio/webm", "m4a": "audio/mp4", "ogg": "audio/ogg", "wav": "audio/wav"}


REFUSED = []                                                    # on your own computer: Sarvam did not accept the key, so the app goes on without it


def live() -> bool:
    return bool(api_key()) and os.environ.get("LIVE", "on") != "off" and not REFUSED


POOL = ThreadPoolExecutor(max_workers=16, thread_name_prefix="sarvam")     # shared, so no request waits for threads to start


def with_key(job, *args):
    """Run in another thread, still using this visitor's own key."""
    return POOL.submit(contextvars.copy_context().run, job, *args)


def look_closer(said: str, before: str, lang: str = "hi") -> dict:
    """Sarvam-105B sorts the answer while Prism checks for distress. Either one can raise the alarm."""
    meaning, risk = with_key(sort_answer, said, before), with_key(danger, said)
    care = {"kind": "distress", "excuse": "other", "words": ""}
    try:
        meant = meaning.result()
    except SarvamError as e:
        print("Understanding skipped:", e)
        meant = talk.guess(said)
    try:
        worried = risk.result() >= DANGER
    except SarvamError as e:                                    # slower backup: our word list, on an English copy
        print("Prism skipped:", e)
        worried = talk.is_distress(in_english(said, lang))
    return care if worried else meant


def voices(lines: list[tuple[str, bool]], lang: str, voice: str = "shubh") -> list[str]:
    """Each sentence is spoken at the same time, so a long reply is ready as fast as its longest sentence."""
    jobs = [with_key(speak_fixed if same_for_all else speak_b64, text, lang, VOICES[voice]) for text, same_for_all in lines]
    try:
        return [j.result() for j in jobs]
    except SarvamError as e:                                    # voice is a bonus: the screen still shows the words
        print("Voice skipped:", e)
        return []


class Practice:
    """A pretend market with its own clock, so the whole day can be shown in a few minutes."""

    lang, voice, own = "hi", "shubh", None                      # own: (a short clip of their voice, what they say in it), if they asked for it

    def __init__(self, home: Path):
        self.home, self.guard = home, threading.RLock()
        home.mkdir(parents=True, exist_ok=True)
        self.start()

    def start(self, fresh: bool = False) -> None:
        with self.guard:
            mark = self.home / "practice.txt"
            name = mark.read_text().strip() if mark.exists() and not fresh else f"{clock.time_ns()}"
            mark.write_text(name)
            for old in self.home.glob("practice-*"):            # yesterday's voice is not kept
                if not old.name.startswith(f"practice-{name}"):
                    try:
                        old.unlink()
                    except OSError:
                        pass                                    # still open on Windows, goes next time
            self.name, self.today = name, date.today()
            self.broker = PracticeBroker(self.home / f"practice-{name}-orders.db")
            self.day = Day(self.today, Log(self.home / f"practice-{name}-log.db"), self.broker)
            self.day.open_result = self._open
            log = self.day.log.read(self.today)
            self.base = max([datetime.combine(self.today, time(9, 0)), *(at for at, _, _ in log)])
            self.zero, self.pending, self.said = clock.monotonic(), None, []
            self.prices, self.candles, self.beats = {"NIFTY CE": 120.0, "NIFTY PE": 110.0}, {}, 0
            self._history(name)
            self.answers = sum(k == "answer" for _, k, _ in log)

    def _history(self, seed: str) -> None:
        for i, (s, last) in enumerate(self.prices.items()):         # made-up, ending at today's price
            rng, bars = random.Random(f"{seed}{i}"), []
            for _ in range(36):
                first = max(5.0, last + rng.uniform(-3.2, 3.0))
                bars.append([first, max(first, last) + rng.uniform(0, 1.6), min(first, last) - rng.uniform(0, 1.6), last])
                last = first
            self.candles[s] = [[round(x, 2) for x in b] for b in reversed(bars)]

    def live(self) -> bool:
        return live()

    def tell(self, text: str, parts: list, own: bool = False) -> dict:
        """What to show and what to say, in the language they chose. `own`: this reply may be in their own voice."""
        lines = [(talk.as_woman(t), same) if self.voice in WOMEN else (t, same) for t, same in talk.sentences(parts, self.lang)]
        text = talk.as_woman(text) if self.voice in WOMEN else text
        line = " ".join(t for t, _ in lines)
        mine = own and self.own and self.live() and with_key(self._own_voice, lines, parts)
        audio = voices(lines, self.lang, self.voice) if self.live() else []      # made at the same time, in case theirs fails
        if mine and (theirs := mine.result()):
            audio = theirs
            if "bulbul" in (done := WORKED.get() or []):
                done.remove("bulbul")                       # it was not heard
        return {"text": text if self.lang == "hi" else line, "voice": line, "lang": self.lang, "audio": audio}

    def _own_voice(self, lines: list, parts: list) -> list[str] | None:
        """Only our fixed sentences, as one piece. Words they typed or said on the call are never put into their voice.
        Where the reply quotes the morning, the page plays the real recording ("mine")."""
        text = " ".join(t for t, same in lines if same)
        if len(text) < 40:                                      # very short lines come out wrong
            return None
        try:
            return ["mine"] * any(line == talk.MORNING[1] and extra for line, extra in parts) + [speak_as(*self.own, text, self.lang)]
        except (SarvamError, ValueError) as e:
            print("Own voice skipped:", e)
            return None

    def now(self) -> datetime:
        # The practice clock never runs past the market, however long the page stays open.
        return min(self.base + timedelta(seconds=clock.monotonic() - self.zero), datetime.combine(self.today, time(15, 29)))

    def jump(self, to: datetime) -> None:
        self.base, self.zero = max(to, self.now()), clock.monotonic()

    def beat(self) -> None:
        with self.guard:
            self.beats += 1
            for s, p in self.prices.items():
                self._trade_at(s, p + random.uniform(-1.2, 1.2))
                if self.beats % 6 == 0:
                    self.candles[s] = self.candles[s][-47:] + [[self.prices[s]] * 4]
            self.day.tick(self.now())

    def _trade_at(self, symbol: str, price: float) -> None:
        p = self.prices[symbol] = round(max(5.0, price), 2)
        bar = self.candles[symbol][-1]
        self.candles[symbol][-1] = [bar[0], max(bar[1], p), min(bar[2], p), p]

    # ---- morning
    def hear_promise(self, said: str, sound: tuple[bytes, str] | None, losses: int, typed_why: str = "", lang: str = "hi", voice: str = "shubh") -> dict:
        self.voice = voice if voice in VOICES else "shubh"
        self.lang = lang if lang in LANGS else "hi"
        heavy = talk.is_distress(f"{said} {typed_why}")
        if heavy and not talk.is_unsure(f"{said} {typed_why}"):  # never a promise, and never quoted back
            return {"care": True, "said": said, **self.tell(talk.CARE[0], [(talk.CARE[1], "")])}
        if self.live():
            try:
                rules, why = understand(check.personal(said), self.lang, with_key)
            except Despair:
                return {"care": True, "said": said, **self.tell(talk.CARE[0], [(talk.CARE[1], "")])}
        else:                                                   # demo mode cannot understand speech
            rules = Rules(max_losses=losses)
            why = typed_why or (said.partition("kyunki")[2] or said.partition("क्योंकि")[2]).strip(" .,।")
            said = said or f"Agar {losses} loss hue, toh main band karunga" + (f", kyunki {why}" if why else "")
        if rules.stop_time and rules.stop_time <= self.now().time():      # a time misheard must not cost the whole day
            raise ValueError("Yeh samay nikal chuka hai. Aage ka samay boliye.")
        if heavy:                                               # the limit still protects them. Their heavy words are not kept or played back
            said, why, sound = rules.spoken(), "", None
        with self.guard:
            self.pending = (rules, said, why, sound)
        return {"said": said, "why": why, "rules": to_json(rules), **({"help": True} if heavy else {}),
                **self.tell(rules.spoken(), rules.numbers())}

    def confirm(self) -> None:
        with self.guard:
            if not self.pending:
                raise ValueError("Pehle apna vaada boliye.")
            rules, said, why, sound = self.pending
            name = f"practice-{self.name}-voice.{sound[1]}" if sound else None
            self.day.promise(rules, self.now(), said, why, name)
            if sound:
                (self.home / name).write_bytes(sound[0])
            self.pending = None
            if self.now().time() < time(9, 20):
                self.jump(datetime.combine(self.today, time(9, 20)))
            self.day.tick(self.now())

    def recording(self) -> Path | None:
        p = self.day._last("promise")
        path = p and p[2]["recording"] and self.home / p[2]["recording"]
        return path if path and path.exists() else None

    def forget(self) -> None:
        if path := self.recording():
            path.unlink()

    # ---- market
    def order(self, symbol: str, side: str) -> None:
        with self.guard:
            if symbol not in self.prices:
                raise ValueError("Yeh symbol practice mein nahi hai.")
            if not self.day.rules:
                raise Refused("Pehle aaj ka vaada.")
            qty = LOT if side == "buy" else self.broker.open_positions().get(symbol, 0)
            if not qty:
                raise Refused("Is mein koi position nahi hai.")
            self.jump(self.now() + timedelta(minutes=4))
            state = self.day.tick(self.now())                   # the clock moved: a stop time may have passed
            if side == "buy":
                if state not in ("watching", "locked"):      # when locked, the broker refuses it itself
                    raise Refused("Limit lag chuki hai. Ab sirf band kar sakte hain.")
                rules, held = self.day.rules, self.broker.open_positions()
                if rules.max_trades and not held.get(symbol) and len(self.day.account(rules).entries) >= rules.max_trades:
                    raise Refused(f"Aaj ke {rules.max_trades} trade ho chuke hain. Ab sirf band kar sakte hain.")
            self.broker.place(symbol, side, qty, Decimal(str(self.prices[symbol])), self.now())
            self.day.tick(self.now())

    def drop(self, symbol: str) -> None:
        with self.guard:
            if symbol in self.prices:
                self._trade_at(symbol, self.prices[symbol] - 14)
                self.day.tick(self.now())

    def do(self, path: str, q: dict) -> bool:
        """The plain buttons. False if there is no such button."""
        jobs = {"/api/confirm": self.confirm, "/api/order": lambda: self.order(q.get("symbol", ""), q.get("side", "")),
                "/api/drop": lambda: self.drop(q.get("symbol", "")), "/api/forget": self.forget,
                "/api/new": lambda: self.start(fresh=True)}
        if path not in jobs:
            return False
        jobs[path]()
        return True

    # ---- the call
    def pick(self, typed: bool = False) -> dict:
        """`typed`: there is no recording of the morning, so their own reason is read out before the question."""
        with self.guard:
            events = self.day.log.read(self.today)
            hit, p = self.day._last("limit_hit"), self.day._last("promise")
            if not hit:
                raise ValueError("Abhi koi call nahi hai.")
            for _ in range(sum(k == "call" for _, k, _ in events) - sum(k == "picked" for _, k, _ in events)):
                self.day.log.add(self.today, self.now(), "picked")
            self.said, self.answers = [], 0
            return {"at": hit[2]["hit_at"][11:16], "why": hit[2]["why"], "said": p[2]["said"], "reason": p[2]["why"],
                    "recording": bool(self.recording()), "ask": self.tell(talk.ASK[0], ([(talk.MORNING[1], p[2]["why"])] if typed and p[2]["why"] else []) + [(talk.ASK[1], "")])}

    def answer(self, said: str) -> dict:
        hit, p = self.day._last("limit_hit"), self.day._last("promise")
        if not hit:
            raise ValueError("Abhi koi call nahi hai.")
        before = " / ".join(self.said)
        if talk.is_distress(said):
            meant = {"kind": "distress", "excuse": "other", "words": ""}
        elif self.live():
            meant = look_closer(check.personal(said), before, self.lang)
        else:
            meant = talk.guess(said)
            if self.lang not in ("hi", "en"):                   # our word lists cannot read it well, so it is not repeated back
                meant = {**meant, "words": ""}
        with self.guard:
            self.said.append(check.personal(said))
            self.answers += 1
            self.day.log.add(self.today, self.now(), "answer", meant=meant["kind"], excuse=meant["excuse"])  # not the words
            out = talk.answer(meant, self.day.state(self.now()), p[2]["why"], hit[2]["hit_at"][11:16], self.answers)
        parts = out.pop("parts")
        return {**out, **self.tell(out["text"], parts, own=out["kind"] != "distress"), "said": said}

    def view(self) -> dict:
        with self.guard:
            now = self.now()
            events = self.day.log.read(self.today)
            kinds = [k for _, k, _ in events]
            net = self.broker.open_positions()
            p, h = self.day._last("promise"), self.day.hisaab()
            avg = {s: float(e) for s, e in self._average().items()}
            answers = [d["excuse"] for _, k, d in events if k == "answer" and d["meant"] == "continue"]
            return {"live": self.live(), "practice": True, "lang": self.lang, "time": f"{now:%H:%M}", "state": self.day.state(now),
                    "promise": p and {"said": p[2]["said"], "why": p[2]["why"], "rules": p[2]["rules"],
                                      "recording": bool(self.recording())},
                    "ringing": kinds.count("call") > kinds.count("picked"),
                    "care": any(k == "answer" and d["meant"] == "distress" for _, k, d in events),
                    "excuses": answers,
                    "orders": [{"time": d["when"][11:16], "side": d["side"], "symbol": d["symbol"], "qty": d["qty"],
                                "price": float(d["price"])} for _, k, d in events if k == "fill"][::-1],
                    "market": [{"symbol": s, "price": pr, "qty": int(net.get(s, 0)), "candles": self.candles[s],
                                "avg": round(avg[s], 2) if s in net else None,
                                "open": round((pr - avg[s]) * int(net[s])) if s in net else None}
                               for s, pr in self.prices.items()],
                    "hisaab": {k: float(v) if isinstance(v, Decimal) else v for k, v in h.items()}}

    def _open(self) -> Decimal:
        avg = self._average()
        return sum(((Decimal(str(self.prices[s])) - avg[s]) * q for s, q in self.broker.open_positions().items() if q and s in self.prices), Decimal(0))

    def _average(self) -> dict:
        cost: dict[str, list] = {}
        for _, f in self.broker._all():
            q, a = cost.get(f.symbol, [Decimal(0), Decimal(0)])
            if f.side == "buy":
                cost[f.symbol] = [q + f.qty, (q * a + f.qty * f.price) / (q + f.qty)]
            else:
                cost[f.symbol] = [q - f.qty, a]
        return {s: a for s, (q, a) in cost.items()}


class Handler(BaseHTTPRequestHandler):
    app: Practice

    def send(self, body: bytes, kind: str, status: int = 200) -> None:
        self.send_response(status)
        self.send_header("Content-Type", kind)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body)

    def send_json(self, data: dict, status: int = 200) -> None:
        self.send(json.dumps(data, ensure_ascii=False).encode(), "application/json; charset=utf-8", status)

    def do_GET(self) -> None:
        path = urlparse(self.path).path
        if path in PAGES:
            self.send((HERE / PAGES[path]).read_bytes(), "text/html; charset=utf-8")
        elif path == "/api/news":
            self.send_json({"items": news.latest()})
        elif path == "/api/state":
            self.send_json(self.app.view())
        elif path == "/api/recording" and (sound := self.app.recording()):
            self.send(sound.read_bytes(), KINDS.get(sound.suffix[1:], "application/octet-stream"))
        elif path.startswith("/static/") and (f := HERE / "static" / Path(path).name).suffix in STATIC and f.is_file():
            self.send(f.read_bytes(), STATIC[f.suffix])
        else:
            self.send_json({"error": "Not found"}, 404)

    def words(self) -> tuple[str, tuple[bytes, str] | None]:
        """Typed text, or a recording. Without Sarvam a recording is kept but not understood."""
        size = int(self.headers.get("Content-Length") or 0)
        if not 0 <= size <= MAX_BODY:
            raise ValueError("Recording bahut badi hai.")
        body, kind = self.rfile.read(size), self.headers.get("Content-Type", "")
        if kind.startswith("text/plain"):
            return body.decode("utf-8", "replace").strip()[:500], None
        ext = next((v for k, v in KIND_OF.items() if k in kind), "webm")
        return (hear_bytes(body, "voice." + ext) if live() else ""), (body, ext)

    def do_POST(self) -> None:
        origin = self.headers.get("Origin")
        if origin and urlparse(origin).netloc != self.headers.get("Host"):
            return self.send_json({"error": "Not allowed"}, 403)          # another website is trying to act for you
        url = urlparse(self.path)
        q = {k: v[0] for k, v in parse_qs(url.query).items()}
        a = self.app
        try:
            if url.path == "/api/do":                                # the notes page talks to both versions the same way
                req = json.loads(self.rfile.read(min(int(self.headers.get("Content-Length") or 0), MAX_BODY)))
                if not isinstance(req, dict) or req.get("do") not in ("/api/note", "/api/check", "/api/limit"):
                    raise ValueError("Yeh button yahan nahi hai.")
                if req["do"] == "/api/limit" and (req.get("csv") or req.get("amounts")):
                    return self.send_json({"result": limit.from_file(str(req["csv"])) if req.get("csv") else limit.from_amounts(str(req["amounts"]))})
                said = str(req.get("text") or "").strip()[:check.LONG]
                if req.get("audio") and live():
                    ext = next((v for k, v in KIND_OF.items() if k in str(req.get("kind"))), "webm")
                    said = hear_bytes(base64.b64decode(str(req["audio"])), "voice." + ext)
                if not said:
                    raise ValueError("Kuch sunai nahi diya. Likh kar bhejiye.")
                if req["do"] == "/api/limit":
                    return self.send_json({"result": limit.from_words(said[:500], live(), with_key)})
                return self.send_json({"result": check.look(said, live()) if req["do"] == "/api/check" else notes.take(check.hidden(said[:500]), live(), with_key) | {"text": said[:500]}})
            if url.path == "/api/promise":
                said, sound = self.words()
                if live() and not said:
                    raise ValueError("Apni limit boliye ya likhiye.")
                d = a.hear_promise(said, sound, int(q.get("losses", 2)), q.get("why", "").strip()[:150], q.get("lang", "hi"), q.get("voice", "shubh"))
                return self.send_json(d)
            if url.path == "/api/answer":
                said, _ = self.words()
                if not said:
                    raise ValueError("Demo mode sun nahi sakta. Apna jawab likhiye." if not live() else "Kuch sunai nahi diya.")
                return self.send_json(a.answer(said))
            self.rfile.read(min(int(self.headers.get("Content-Length") or 0), MAX_BODY))
            if url.path == "/api/pick":
                return self.send_json(a.pick())
            if not a.do(url.path, q):
                return self.send_json({"error": "Not found"}, 404)
            self.send_json(a.view())
        except (SarvamError, Refused, ValueError) as e:
            if getattr(e, "status", 0) in (401, 402, 403):
                REFUSED.append(e.status)
                e = "Sarvam ne key nahi maani. .env mein key dekhiye. Ab app bina Sarvam ke chal raha hai: limit likh kar aage badhiye."
            self.send_json({"error": str(e)}, 400)

    def log_message(self, *args) -> None:
        pass


def make_server(port: int, home: Path) -> ThreadingHTTPServer:
    app = Practice(home)
    server = ThreadingHTTPServer(("127.0.0.1", port), type("H", (Handler,), {"app": app}))
    server.daemon_threads = True

    def beat():
        while True:
            try:
                app.beat()
            except Exception as e:                               # the page then shows "not watching"
                print("Watching stopped for a moment:", type(e).__name__)
            clock.sleep(1)
    threading.Thread(target=beat, daemon=True).start()
    return server


def serve(port: int, home: Path = Path(".circuit")) -> None:
    server = make_server(port, home)
    print(f"Open http://localhost:{port}   ({'Sarvam live' if live() else 'DEMO MODE, no Sarvam key set'})")
    print("Practice market, pretend money. Press Ctrl+C to stop.")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
