"""The hosted demo. The server keeps nothing: each visitor's practice day travels with them, signed.

Their recording never leaves the browser except to be understood by Sarvam, and is not stored here.
"""
from __future__ import annotations

import base64
import hashlib
import hmac
import io
import ipaddress
import json
import os
import re
import threading
import time as clock
import wave
import zlib
from collections import defaultdict, deque
from datetime import date, datetime, time, timedelta
from http.server import BaseHTTPRequestHandler
from urllib.parse import urlparse

from . import agent, app, before, brokers, check, limit, notes, people, talk, told
from .day import Day, MemoryBroker, MemoryLog, Refused, from_json, to_json
from .sarvam import OWN_KEY, WORKED, SarvamError, check_key, dictate, hear_bytes, read_picture

# The practice day follows the clock in India, wherever this server runs.
os.environ["TZ"] = "IST-5:30"
if hasattr(clock, "tzset"):
    clock.tzset()

MAX_BODY, MAX_SOUND, MAX_STATE, MAX_SHOT = 2_500_000, 1_200_000, 200_000, 1_700_000
# Free turns on our Sarvam credits: enough to try one full round. After that, visitors bring their own key.
PER_REAL = 30                                         # a real trading day needs more: one for each trade, and a few for the call
PER_VISIT, PER_HOUR, PER_SERVER = 8, 64, 400         # one visitor a day, one address an hour, one server a day


def _secret() -> bytes:
    key = os.environ.get("STATE_SECRET") or os.environ.get("SARVAM_API_KEY") or "practice only"
    return hashlib.sha256(b"apna-circuit-day:" + key.encode()).digest()


def seal(data: dict) -> str:
    body = base64.urlsafe_b64encode(zlib.compress(json.dumps(data, ensure_ascii=False).encode())).decode()
    if len(body) + 65 > MAX_STATE:                            # we would refuse it next time, and the day would open again
        raise ValueError("Aaj bahut zyada trade ho gaye. Itne hum nahi rakh sakte.")
    return body + "." + hmac.new(_secret(), body.encode(), hashlib.sha256).hexdigest()


def unseal(token) -> dict | None:
    if not isinstance(token, str) or len(token) > MAX_STATE:
        return None
    body, _, mark = token.rpartition(".")
    if not hmac.compare_digest(hmac.new(_secret(), body.encode(), hashlib.sha256).hexdigest(), mark):
        return None
    d = json.loads(zlib.decompressobj().decompress(base64.urlsafe_b64decode(body), 2_000_000))
    return d if d.get("today") == str(date.today()) else None        # a new day starts clean


class Meter:
    """Keeps one visitor from using up the Sarvam credits. Counts live in this server's memory only."""

    def __init__(self, each: int = PER_HOUR, all_day: int = PER_SERVER, window: int = 3600):
        self.each, self.all_day, self.window = each, all_day, window
        self.guard, self.seen, self.day, self.total = threading.Lock(), defaultdict(deque), None, 0

    def full(self, who: str) -> bool:
        with self.guard:
            return self.day == date.today() and (self.total >= self.all_day or sum(clock.time() - t <= self.window for t in self.seen.get(who, ())) >= self.each)

    def allow(self, who: str) -> bool:
        with self.guard:
            now, today = clock.time(), date.today()
            if self.day != today:
                self.day, self.total = today, 0
                self.seen.clear()
            q = self.seen[who]
            while q and now - q[0] > self.window:
                q.popleft()
            if len(q) >= self.each or self.total >= self.all_day:
                return False
            q.append(now)
            self.total += 1
            return True

    def back(self, who: str) -> None:
        """Gives a turn back when the thing it was taken for did not happen."""
        with self.guard:
            if self.seen.get(who):
                self.seen[who].pop()
                self.total -= 1


METER = Meter()
ORDERS = Meter(20, 200)                                # test orders sent to the brokers' test servers
QUIET = Meter(40, 10**6)                                # noises on an open microphone that cost a visitor nothing, in an hour
DAILY = Meter(160, 10**9, 86400)                      # one address in a day, so that nobody can use up everyone's share


def address(ip: str) -> str:
    """One home or phone can change the end of an IPv6 address at will, so the first half is what counts."""
    try:
        a = ipaddress.ip_address(ip)
        a = getattr(a, "ipv4_mapped", None) or a
        return str(ipaddress.ip_network((a, 64), strict=False)) if a.version == 6 else str(a)
    except ValueError:
        return ip


GUEST_SHOTS, SHOTS = Meter(3, 60, 86400), Meter(10, 60, 86400)      # each screenshot costs half a rupee
TALKS = Meter(2, 40)                                   # live talks: about five rupees each at most, on our credits
OWN_VOICES = Meter(8, 150, 86400)                     # replies in their own voice, about a quarter of a rupee each
GUESTS = Meter(10, 300, 86400)         # message checks without signing in. Judges and families often share one address


class Visit(app.Practice):
    """One visitor's practice day, rebuilt for each request."""

    real = False                                             # a real trading day: they tell us each result, and nothing is simulated

    fills = ()                                              # what the dummy broker's screen sent along
    link = None                                             # a broker that sends the trades by itself: its kind, what was already there, and how the last look went

    def __init__(self, token=None, who: str = "", real: bool = False, broker: str = ""):
        self.guard, self.who, self.off, self.beats, self.spent = threading.RLock(), who, False, 0, False
        d = unseal(token)
        self.fresh = d is None
        if d is None:
            self.real = real
            self.link = {"kind": broker} if real and broker in brokers.ALL else None
            self.start()
            return
        self.real, self.undone = bool(d.get("real")), int(d.get("undone") or 0)
        self.link = d["link"] if (d.get("link") or {}).get("kind") in brokers.ALL else None
        self.today, self.turns = date.fromisoformat(d["today"]), d["turns"]
        self.broker = MemoryBroker(d["orders"], d["flags"])
        self.day = Day(self.today, MemoryLog(d["rows"]), self.broker)
        self.day.open_result = self._open
        self._hours()
        self.base, self.zero = datetime.fromisoformat(d["base"]), d["zero"]
        self.lang, self.voice = d.get("lang", "hi"), d.get("voice", "shubh")
        self.prices, self.said, self.answers = d["prices"], d["said"], d["answers"]
        self.candles = {s: [[p] * 4] for s, p in self.prices.items()}     # the browser keeps the real chart
        p = d["pending"]
        self.pending = p and (from_json(p[0]), p[1], p[2], None)

    def start(self, fresh: bool = False) -> None:
        self.turns = getattr(self, "turns", 0)                    # a new practice day does not reset the credits used
        self.link = self.link and {"kind": self.link["kind"]}
        self.today, self.broker = date.today(), MemoryBroker()
        self.day = Day(self.today, MemoryLog(), self.broker)
        self.day.open_result = self._open
        self._hours()
        self.base, self.zero = datetime.combine(self.today, time(9, 0)), clock.time()
        self.pending, self.said, self.answers = None, [], 0
        self.prices, self.candles, self.fresh = {"NIFTY CE": 120.0, "NIFTY PE": 110.0}, {}, True
        self._history(str(clock.time_ns()))

    # ---- a real trading day
    def _hours(self) -> None:
        if self.real:
            self.day.close = time(23, 59)

    def told(self, amounts: str) -> None:
        """Several trades told in one breath, saved together: all of them or none, so a lost connection cannot count one twice."""
        each = amounts.split(",")
        if not 1 <= len(each) <= 20 or not all(re.fullmatch(r"0|-?[1-9]\d{0,6}", a) for a in each):
            raise ValueError("Rakam poore rupaye mein likhiye, 1 se 99,99,999 tak.")
        if self.link:
            raise Refused("Yahan trade broker se aate hain.")
        if not self.day.rules:
            raise Refused("Naya din hai. Pehle aaj ka vaada boliye.")
        now = self.now()
        if self.day.tick(now) != "watching":
            raise Refused("Aaj ke liye band hai. Kal milte hain.")
        self._add([(f"Trade {len(self.broker.orders) // 2 + i}", int(a)) for i, a in enumerate(each, 1)], now)

    def _add(self, trades: list, now: datetime) -> None:
        for name, a in trades:
            self.broker.place(name, "buy", 1, 10**8, now)
            self.broker.place(name, "sell", 1, 10**8 + a, now)
        self.day.tick(now)

    def sync(self) -> None:
        """Look at the broker once. Trouble is shown, never hidden."""
        if not self.link:
            raise ValueError("Yeh button yahan nahi hai.")
        k, now = self.link, self.now()
        state, stop = self.day.state(now), self.day.rules and self.day.rules.stop_time
        shut = state in ("locked", "close_first", "locking")
        if state not in ("watching", "not_watching") and not shut or shut and k["kind"] == "sample":
            self.day.tick(now)
            return
        broker = brokers.ALL[k["kind"]]                       # read before the clock closes the day: trades made while this page was in the background still count
        try:
            if k["kind"] == "sample":
                k["step"] = min(k.get("step", -1) + 1, broker.ENDS)
                fills = broker.day(k["step"])
            elif k["kind"] == "dummy":
                fills = broker.given(self.fills)
            elif not broker.ready():
                raise brokers.BrokerError("token")
            else:
                fills = broker.book(k.get("mine", []))
            done, k["open"], k["skipped"] = brokers.closed(fills)
        except brokers.BrokerError as e:
            print("Broker:", e)
            k["trouble"] = "token" if str(e) == "token" else "quiet"
            self.day.tick(now)
            return
        k["trouble"], k["at"], k["ended"] = "", f"{now:%H:%M:%S}", k["kind"] == "sample" and k["step"] == broker.ENDS
        if k["kind"] == "dummy" and "seen" not in k:           # their earlier dummy trades today came before this promise
            k["seen"] = [t["id"] for t in done]
        seen = k.setdefault("seen", [])
        new, placed = [t for t in done if t["id"] not in seen], k.setdefault("placed", {})
        for t in done:                                         # a part of an order came late, so a trade already counted has another result now
            was = placed.get(t["id"])
            if was and was[1] != t["result"] and not shut and 2 * was[0] + 1 < len(self.broker.orders):
                self.broker.orders[2 * was[0] + 1][3], was[1] = str(10**8 + t["result"]), t["result"]
                self._again()
        seen += [t["id"] for t in new]                    # never forgotten: a short reply must not make an old trade new again
        past = not shut and stop and now.time() >= stop
        early = [t for t in new if not shut and not (past and t["at"][11:16] >= f"{stop:%H:%M}")]
        placed.update({t["id"]: [len(self.broker.orders) // 2 + i, t["result"]] for i, t in enumerate(early)})
        if early:                                              # with their own time, if the page came back after the stop time
            self._add([(t["name"], t["result"]) for t in early], datetime.combine(self.today, stop) - timedelta(minutes=1) if past else now)
        self.day.tick(now)
        late = [t for t in new if t not in early]
        hit = (self.day._last("limit_hit") or (0, 0, {}))[2].get("hit_at", "")
        pre = [t for t in late if shut and t["at"] and t["at"][11:19] < hit[11:19] and k["kind"] != "sample"]
        if pre:                                                # made before the limit, but the broker did not answer in time to count them
            k["pre"], k["pre_sum"] = k.get("pre", 0) + len(pre), k.get("pre_sum", 0) + sum(t["result"] for t in pre)
        late = [t for t in late if t not in pre]
        if late:                                               # after the limit. They are not in the day's account, but they are said
            k["late"], k["late_sum"] = k.get("late", 0) + len(late), k.get("late_sum", 0) + sum(t["result"] for t in late)

    def confirm(self) -> None:
        super().confirm()
        if self.link:
            self.sync()

    def test_order(self) -> None:
        """Only on a broker's test server: buy and sell one share, so there is a trade to find."""
        if not self.link or brokers.ALL[self.link["kind"]].made_up or self.day.tick(self.now()) != "watching":
            raise ValueError("Yeh button yahan nahi hai.")
        if len(mine := self.link.setdefault("mine", [])) >= 40 or not ORDERS.allow(self.who):
            raise ValueError("Aaj ke test trade khatam. Kal phir bhej sakte hain.")
        try:
            mine += brokers.ALL[self.link["kind"]].test_order()
        except brokers.BrokerError as e:
            print("Broker order:", e)
            raise ValueError("Broker ke Sandbox ne test order nahi liya. Thodi der mein phir koshish kijiye.") from None
        self.sync()

    undone, UNDO = 0, 2

    def undo(self, which: str = "0", to: str | None = None, nth: str | None = None, was: str | None = None) -> None:
        """Take one entry back, or put its amount right. Twice a day at most, and not after the limit.
        `which` counts from the last one. The page sends `nth`, counted from the first, and the amount it `was`: a trade saved in between must not move the change to another entry."""
        orders = self.broker.orders
        if self.day.tick(self.now()) != "watching" or not orders:
            raise Refused("Ab yeh entry nahi hat sakti.")
        at = len(orders) - 2 * (int(which) + 1) if re.fullmatch(r"\d{1,3}", which) else -1
        if nth is not None:
            at = 2 * int(nth) if re.fullmatch(r"\d{1,3}", nth) and 2 * int(nth) < len(orders) else -1
        if at < 0:
            raise ValueError("Yeh entry nahi mili.")
        if was is not None and str(int(float(orders[at + 1][3])) - 10**8) != was:
            raise Refused("List badal gayi hai. Phir se dekh kar badliye.")
        if to is not None and not re.fullmatch(r"0|-?[1-9]\d{0,6}", to):
            raise ValueError("Rakam poore rupaye mein likhiye, 1 se 99,99,999 tak.")
        if self.undone >= self.UNDO:
            raise Refused("Aaj do entry badal chuke hain. Ab aur nahi badal sakti.")
        self.undone += 1
        if to is None:
            del orders[at:at + 2]
        else:
            orders[at + 1][3] = str(10**8 + int(to))
        self._again()
        if self.day._last("limit_hit"):                          # they put an entry right, and that reached the limit: nobody traded past it
            self.day.log.add(self.today, self.now(), "fixed", "fixed")

    def _again(self) -> None:
        """The day's fills are written again from the entries as they are now."""
        self.day.log.rows = [r for r in self.day.log.rows if not str(r[3]).startswith("fill:")]
        self.day.tick(self.now())

    def pause(self, sign: str) -> dict:
        """Their words sounded like chasing. The same fixed sentences as on the call, before the limit. It only suggests."""
        if sign not in told.SIGNS or self.day.tick(self.now()) != "watching":
            raise ValueError("Abhi rukne ki baat nahi hai.")
        why = self.day._last("promise")[2]["why"]
        parts = [(talk.LINES[sign][1], ""), *([(talk.MORNING[1], why)] if why else []), (talk.AGAIN[1], "")]
        text = f"{talk.LINES[sign][0]} " + (f"{talk.MORNING[0]}, “{why}”. " if why else "") + talk.AGAIN[0]
        return self.tell(text, parts, own=True)

    def stop(self) -> None:
        """They choose to stop now, before the limit. It closes the day like the limit does, without a call."""
        now = self.now()
        if self.day.tick(now) != "watching":
            raise Refused("Aaj ke liye band hai. Kal milte hain.")
        self.day._hit(now, now, "stopped by choice")
        self.day.log.add(self.today, now, "picked")
        self.day.tick(now)

    def do(self, path: str, q: dict) -> bool:
        if not self.real:
            return super().do(path, q)
        jobs = {"/api/confirm": self.confirm, "/api/trade": lambda: self.told(q.get("result", "")), "/api/undo": lambda: self.undo(q.get("which", "0"), q.get("to"), q.get("nth"), q.get("was")), "/api/stop": self.stop, "/api/forget": self.forget}
        if self.link:                                             # a test day may be tried again
            jobs |= {"/api/sync": self.sync, "/api/order": self.test_order, "/api/new": lambda: self.start(True)}
            jobs.pop("/api/undo")
        if path in jobs:
            jobs[path]()
        return path in jobs

    def token(self) -> str:
        p = self.pending
        return seal({"today": str(self.today), "real": self.real, "undone": self.undone, "link": self.link, "turns": self.turns, "lang": self.lang, "voice": self.voice, "orders": self.broker.orders,
                     "flags": sorted(self.broker.flags), "rows": self.day.log.rows, "base": self.base.isoformat(),
                     "zero": self.zero, "prices": self.prices, "said": self.said[-4:], "answers": self.answers,
                     "pending": p and [to_json(p[0]), p[1], p[2]]})

    def now(self) -> datetime:
        if self.real:
            return datetime.now().replace(microsecond=0)
        return min(self.base + timedelta(seconds=max(0, clock.time() - self.zero)), datetime.combine(self.today, time(15, 29)))

    def jump(self, to: datetime) -> None:
        if self.real:                                             # the clock is the real one
            return
        self.base, self.zero = max(to, self.now()), clock.time()

    # ---- credits
    def live(self) -> bool:
        if OWN_KEY.get():                                         # their own credits, so our caps do not apply
            return True
        return app.live() and os.environ.get("LIVE", "on") != "off" and not self.off and (self.spent or self.turns < (PER_REAL if self.real else PER_VISIT))

    def view(self) -> dict:
        key = "own" if OWN_KEY.get() else "trial" if self.live() else "needed"
        view = {**super().view(), "key": key, "real": self.real, "brokers": brokers.ready() if self.real else [], "agent": bool(agent.setup())}
        if self.real:
            view["trades"] = [{"time": s[4][11:16], "result": int(float(s[3])) - 10**8} for s in self.broker.orders[1::2]][::-1]
            view["orders"] = []
            view["changes"] = max(0, self.UNDO - self.undone)
            view["fixed"] = bool(self.day._last("fixed"))
        if self.link:
            b = brokers.ALL[self.link["kind"]]
            view["broker"] = {**{k: self.link.get(k) for k in ("kind", "open", "skipped", "at", "trouble", "ended", "late", "late_sum", "pre", "pre_sum")}, "name": b.name, "title": b.title or f"{b.name} Sandbox", "sandbox": not b.made_up, "reads": b.reads, "note": b.note, "ready": b.ready(), "sent": len(self.link.get("mine", [])) // 2}
            for t, s in zip(view["trades"], self.broker.orders[1::2][::-1]):
                t["name"] = s[0]
        return view

    def spend(self) -> None:
        """Called once before a request that uses Sarvam. Over the limit, the day goes on in typed mode."""
        if self.live() and not OWN_KEY.get():
            if METER.allow(self.who) and DAILY.allow(self.who):
                self.turns += 1
                self.spent = True                              # this request is paid for, even if it was the last free one
            else:
                self.off = True

    # ---- the recording stays with the visitor
    def recording(self):
        return None

    def forget(self) -> None:
        pass

    def see(self, prices) -> None:
        """The browser moves the pretend prices. Nothing real depends on them."""
        for s in self.prices:
            v = prices.get(s) if isinstance(prices, dict) else None
            if isinstance(v, (int, float)) and not isinstance(v, bool) and 5 <= v <= 1000:
                self.prices[s] = round(float(v), 2)
                self.candles[s][-1] = [self.prices[s]] * 4 if not self.fresh else self.candles[s][-1]


def run(req: dict, who: str, key: str = "", token: str = "") -> dict:
    """`key` is the visitor's own Sarvam key, if they brought one. It is used for this request and then dropped."""
    if key and not re.fullmatch(r"[A-Za-z0-9_\-]{8,200}", key):
        raise ValueError("Yeh Sarvam key jaisi nahi lagti.")
    mark, models, start = OWN_KEY.set(key), [], clock.monotonic()
    seen = WORKED.set(models)
    try:
        do = req.get("do")
        out = check_message(req, token, who) if do == "/api/check" else past_trades(req, who) if do == "/api/limit" else _run(req, who)
        if models:
            out["work"] = {"models": list(models), "seconds": round(clock.monotonic() - start, 1)}
        return out
    finally:
        OWN_KEY.reset(mark); WORKED.reset(seen)


def clean(text) -> str:
    return re.sub("[\ud800-\udfff]", "", str(text or "")).strip()      # half an emoji cannot be sent on


def sound_of(req: dict) -> tuple[bytes, str]:
    data = base64.b64decode(str(req["audio"]), validate=True)
    if len(data) > MAX_SOUND:
        raise ValueError("Recording bahut badi hai. 25 second se kam boliye.")
    return data, "voice." + {"audio/mp4": "m4a", "audio/ogg": "ogg", "audio/wav": "wav", "audio/mpeg": "mp3"}.get(re.split("[; ]", str(req.get("kind", "")))[0], "webm")


def check_message(req: dict, token: str, who: str = "") -> dict:
    """Typed messages: ten a day for anyone, so a person in a hurry need not sign in first. Twenty a day after signing in,
    and voice too. No limit with their own key. A message we have already judged is free for everyone.
    After that they get the plain rules, and are told so."""
    said, need = clean(req.get("text")), None
    if len(said) > check.LONG:
        raise ValueError("Yeh 2,000 akshar se lamba hai. Do hisson mein check kijiye.")
    live = bool(OWN_KEY.get()) or bool(said) and not req.get("audio") and not req.get("image") and check.known(said)
    if req.get("image"):
        jpeg = base64.b64decode(str(req["image"]), validate=True)
        if len(jpeg) > MAX_SHOT or not jpeg.startswith(b"\xff\xd8"):
            raise ValueError("Yeh photo khul nahi payi. Doosra screenshot lijiye.")
        if not live:
            on = app.live() and os.environ.get("LIVE", "on") != "off"
            left = people.take_turn(token) if on else None
            token = token if left is not None else ""
            if not on or not (GUEST_SHOTS.allow(who) if not token else left is not None and left >= 0 and SHOTS.allow(who)):
                raise ValueError("Aaj ke free screenshot khatam. Message likh kar check kijiye.")
        said = read_picture(jpeg)
        cut, half = len(said) > check.LONG, check.LONG // 2 - 2
        if cut:                                               # the end may hold the demand for money
            said = said[:half] + "\n…\n" + said[-half:]
        if not said:
            raise ValueError("Is photo mein shabd nahi mile. Message likhiye.")
        return {"result": {**check.look(said, True), "need": None, "cut": cut}}
    if not live:
        on = app.live() and os.environ.get("LIVE", "on") != "off"
        left = people.take_turn(token) if on else None
        token = token if left is not None else ""              # sign-in is asleep or expired: treat them as a guest, not worse
        live = on and not token and bool(said) and not req.get("audio") and GUESTS.allow("check:" + who) or left is not None and left >= 0 and METER.allow("check:" + hashlib.sha256(token.encode()).hexdigest()[:16])
        need = None if live else "tomorrow" if left is not None else "signin" if people.setup() and not token else "key"
    if req.get("audio"):
        if not live:
            raise ValueError("Bol kar check karne ke liye pehle sign in kijiye. Ya message likhiye." if need == "signin" else "Abhi awaaz nahi sun paaye. Message likhiye.")
        said = hear_bytes(*sound_of(req))
    if not said:
        raise ValueError("Kuch sunai nahi diya. Message likhiye ya paste kijiye.")
    return {"result": {**check.look(said, live), "need": need}}


def past_trades(req: dict, who: str) -> dict:
    """What a limit would have kept. Amounts and files need no AI. Nothing is stored."""
    if req.get("csv"):
        return {"result": limit.from_file(str(req["csv"]))}
    if req.get("amounts"):
        return {"result": limit.from_amounts(str(req["amounts"]))}
    said = clean(req.get("text"))[:500]
    if said and limit.signed(said):
        return {"result": limit.from_words(said, False, app.with_key)}
    live = app.live() and os.environ.get("LIVE", "on") != "off" and (bool(OWN_KEY.get()) or METER.allow("limit:" + who) and DAILY.allow(who))
    if not live and not talk.is_distress(said):
        raise ValueError(limit.WORDS_DOWN)
    if req.get("audio"):
        said = hear_bytes(*sound_of(req))[:500]
    if not said:
        raise ValueError("Kuch sunai nahi diya. Phir boliye, ya rakam likhiye.")
    return {"result": limit.from_words(said, live, app.with_key)}


def own_clip(req: dict) -> bytes | None:
    """A short clip of the visitor's own voice, only if they ticked the box. It is used for this request and then dropped."""
    own = req.get("own")
    if not isinstance(own, dict) or own.get("agree") is not True:
        return None
    try:
        data = base64.b64decode(str(own.get("audio"))[:800_000], validate=True)
        with wave.open(io.BytesIO(data)) as w:
            good = (w.getnchannels(), w.getsampwidth(), w.getframerate()) == (1, 2, 16000) and 1.5 <= w.getnframes() / 16000 <= 15
    except (ValueError, EOFError, wave.Error):
        return None
    return data if good else None


def own_voice(v: Visit, req: dict, who: str) -> None:
    clip, last = own_clip(req), v.day._last("promise")
    if clip and last and v.live() and (OWN_KEY.get() or OWN_VOICES.allow(who)):
        v.own = (clip, last[2]["said"])


OVER = "Free round khatam. Limit neeche likh kar chuniye."


def _run(req: dict, who: str) -> dict:
    path, q = str(req.get("do", "")), req.get("q") if isinstance(req.get("q"), dict) else {}
    q = {str(k): str(v) for k, v in q.items()}
    v = Visit(req.get("state"), who, req.get("real") is True, str(req.get("broker") or ""))
    v.see(req.get("prices"))
    v.fills = req.get("fills")
    stop = v.day.rules and v.day.rules.stop_time
    if v.link and stop and v.now().time() >= stop and not v.day._last("limit_hit"):
        v.sync()                                                # the stop time passed while the page was away: look at the broker before the day closes
    else:
        v.day.tick(v.now())
    said, sound, tidy = clean(req.get("text"))[:500], None, ""
    out = None
    if path in ("/api/promise", "/api/answer", "/api/pick", "/api/note", *(("/api/say", "/api/pause", "/api/why") if v.real else ())):
        if path == "/api/promise" and q.get("plain"):            # set by hand, with no AI at all
            v.off = True
        if path in ("/api/answer", "/api/pick") and not v.day._last("limit_hit"):      # nothing to answer: do not spend a turn on it
            raise ValueError("Abhi koi call nahi hai.")
        if path == "/api/pause" and q.get("sign") not in told.SIGNS:
            raise ValueError("Abhi rukne ki baat nahi hai.")
        v.spend()
        if path in ("/api/answer", "/api/say", "/api/why") and req.get("audio") and req.get("live") and not v.live():      # the voice was heard by nobody: say why
            raise ValueError(OVER)
        if path == "/api/promise" and not q.get("plain") and req.get("live") and not v.live():      # never make up a promise for someone who spoke one
            raise ValueError(OVER)
        if path != "/api/pick" and req.get("audio"):
            data, name = sound_of(req)
            if path == "/api/note" and v.live():
                try:
                    tidy, said = dictate(data, name)
                except SarvamError as e:                         # the plain words are still worth keeping
                    print("Dictate skipped:", e)
                    said = hear_bytes(data, name)
            else:
                free = q.get("free", "") if path == "/api/answer" else ""        # the mic was open by itself, so a noise is not an answer
                try:
                    said = hear_bytes(data, name) if v.live() else ""
                except SarvamError as e:
                    if not free or e.status or "saaf nahi" not in str(e):
                        raise
                    said = ""
                if free and v.live() and (not said or free == "over" and talk.is_echo(said, clean(req.get("last"))[:600])):
                    if v.spent and QUIET.allow(who):             # nobody said anything: it does not use up a turn
                        v.turns -= 1
                        METER.back(who)
                        DAILY.back(who)
                    return {"state": v.token(), "view": v.view(), "result": {"again": True}, "new": v.fresh}
        if path == "/api/promise":
            if v.live() and not said:
                raise ValueError("Apni limit boliye ya likhiye.")
            if not re.fullmatch(r"[1-9]\d?", number := q.get("losses", "2").strip() or "2"):
                raise ValueError("Loss ki ginti 1 ya usse zyada, poore number mein likhiye.")
            losses = int(number)
            out = v.hear_promise(said, sound, losses, q.get("why", "").strip()[:150], q.get("lang", "hi"), q.get("voice", "shubh"))
        elif path == "/api/pick":
            out = v.pick(q.get("typed") == "1")
        elif path == "/api/say":
            if not said:
                raise ValueError("Kuch sunai nahi diya. Phir boliye, ya rakam likhiye.")
            open_now = v.day.tick(v.now()) == "watching"
            if not open_now and not talk.is_distress(said):
                raise Refused("Aaj ke liye band hai. Kal milte hain." if v.day.rules else "Naya din hai. Pehle aaj ka vaada boliye.")
            out = told.take(said, v.live() and open_now, app.with_key)
            if not open_now or v.link:                          # with a broker joined, only the broker counts trades
                out["trades"], out["missing"] = [], 0
            if out["care"]:
                v.day.log.add(v.today, v.now(), "answer", meant="distress", excuse="other")      # so the helpline stays on screen
                out.update(v.tell(talk.CARE[0], [(*talk.CARE[1:], "")]))
        elif path == "/api/why":
            if not said:
                raise ValueError("Kuch sunai nahi diya. Phir boliye.")
            if v.day.tick(v.now()) != "watching" and not talk.is_distress(said):
                raise Refused("Aaj ke liye band hai. Kal milte hain." if v.day.rules else "Naya din hai. Pehle aaj ka vaada boliye.")
            out = before.take(said, v.live())
            if out["care"]:
                v.day.log.add(v.today, v.now(), "answer", meant="distress", excuse="other")
                out.update(v.tell(talk.CARE[0], [(*talk.CARE[1:], "")]))
            elif out["signs"]:
                out.update({k: x for k, x in v.tell("", before.reply(out["signs"])).items() if k != "text"})
        elif path == "/api/pause":
            own_voice(v, req, who)
            out = v.pause(q.get("sign", ""))
        elif path == "/api/note":
            if not said:
                raise ValueError("Kuch sunai nahi diya. Likh kar bhejiye.")
            said = said[:500]
            out = notes.take(check.hidden(said), v.live(), app.with_key)      # phone, account and UPI details stay here. It judges the words as spoken, not the tidy ones
            out["text"] = said if out["care"] or not tidy else tidy[:500]
        else:
            if not said:
                raise ValueError("Kuch sunai nahi diya. Likh kar bhejiye.")
            own_voice(v, req, who)
            out = v.answer(said)
    elif path == "/api/agent":
        if v.day.state(v.now()) != "locked":
            raise ValueError("Yeh baatcheet din band hone ke baad khulti hai.")
        if not agent.setup() or os.environ.get("LIVE", "on") == "off" or not TALKS.allow(who):             # taken first, so that many at once cannot pass
            raise ValueError("Seedhi baatcheet abhi band hai.")
        try:
            out = agent.address()
        except Exception:
            TALKS.back(who)                                    # a talk that could not start is not counted
            raise
    elif path == "/api/heard":                                  # what was said in the live talk, checked with the same words as everywhere else
        out = {"care": talk.is_distress(said)}
        if out["care"] and v.day._last("promise"):
            v.day.log.add(v.today, v.now(), "answer", meant="distress", excuse="other")
    elif path == "/api/key":
        if not OWN_KEY.get():
            raise ValueError("Pehle apni key daaliye.")
        check_key()
    elif path != "/api/state":
        if path == "/api/confirm" and "said" in q and v.pending and v.pending[1][:80] != q["said"]:      # another tab changed it: never seal what is not on the screen
            raise ValueError("Vaada doosre tab mein badal gaya. Phir se boliye ya likhiye.")
        try:
            if not v.do(path, q):
                raise ValueError("Yeh button yahan nahi hai.")
        except Refused as e:                                    # the day may have moved on: a stop time passed, a lock came
            return {"state": v.token(), "view": v.view(), "result": None, "new": v.fresh, "refused": str(e)}
    return {"state": v.token(), "view": v.view(), "result": out, "new": v.fresh}


class handler(BaseHTTPRequestHandler):
    def reply(self, data: dict, status: int = 200) -> None:
        body = json.dumps(data, ensure_ascii=False).encode()
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self) -> None:
        self.reply({"ok": True, "sarvam": app.live(), "people": people.setup()})

    def do_POST(self) -> None:
        own = (self.headers.get("X-Sarvam-Key") or "").strip()
        try:
            size = int(self.headers.get("Content-Length") or 0)
            if not 0 < size <= MAX_BODY:
                return self.reply({"error": "Recording bahut badi hai."}, 413)
            raw = self.rfile.read(size)
            home = self.headers.get("X-Forwarded-Host") or self.headers.get("Host")
            if urlparse(self.headers.get("Origin") or "").netloc != home:
                return self.reply({"error": "Not allowed"}, 403)
            req = json.loads(raw)
            if not isinstance(req, dict):
                raise ValueError("Galat request.")
            who = address((self.headers.get("X-Real-Ip") or self.headers.get("X-Forwarded-For") or "?").split(",")[0].strip())
            self.reply(run(req, who, own, (self.headers.get("Authorization") or "").removeprefix("Bearer ").strip()))
        except (Refused, SarvamError) as e:
            text = str(e) if isinstance(e, Refused) else "Abhi baat nahi jud paayi. Thodi der mein phir koshish kijiye." if str(e).startswith("Voice Agents") else "Awaaz samajh nahi aayi. Phir se boliye ya likhiye."
            if own and getattr(e, "status", 0) in (401, 402, 403, 429):
                text = "Sarvam ne aapki key nahi maani. Key ya uske credits dekh lijiye."
            self.reply({"error": text}, 400)
            if isinstance(e, SarvamError):
                print("Sarvam:", str(e)[:200])
        except (ValueError, KeyError, TypeError, zlib.error) as e:
            safe = str(e) if isinstance(e, ValueError) and type(e) is ValueError and "\\" not in str(e) and len(str(e)) < 90 and str(e).endswith((".", "?", "!")) else "Kuch gadbad hui."
            self.reply({"error": safe}, 400)
        except Exception as e:                                   # whatever arrives, the person gets an answer
            print("Unexpected:", type(e).__name__)
            self.reply({"error": "Kuch gadbad hui."}, 500)

    def log_message(self, *args) -> None:
        pass
