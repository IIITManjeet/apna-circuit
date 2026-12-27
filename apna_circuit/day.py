"""One trading day: promise, watch, limit hit, close first, locked.

Rules this file keeps:
- There is no unlock. Nothing anyone says, and no AI, can change the state.
- The lock never waits for the call. A failed call is only written to the log.
- We never close a position for the trader, so the lock comes only once he is flat.
- It says "watching" only if it really heard from the broker a moment ago.
- The state is rebuilt from the log, so a restart loses nothing.
"""
from __future__ import annotations

import json
import threading
from dataclasses import dataclass, field
from datetime import date, datetime, time, timedelta, timezone
from decimal import Decimal
from typing import Callable, Protocol

from .engine import Fill, Rules

try:
    import sqlite3
    LogError = sqlite3.Error
except ImportError:                      # some hosts leave it out; MemoryLog does not need it
    sqlite3, LogError = None, OSError

MARKET_OPEN, MARKET_CLOSE = time(9, 15), time(15, 30)
STALE = timedelta(seconds=15)
IST = timezone(timedelta(hours=5, minutes=30))
NAMES = ("max_losses", "max_daily_loss", "max_trades", "stop_time")


class Broker(Protocol):
    """Practice and real brokers both look like this. Real ones must set their own timeouts."""
    practice: bool
    def fills(self, day: date) -> list[tuple[str, Fill]]: ...       # (broker's own id, fill)
    def carried(self, day: date) -> list[Fill]: ...                 # positions held from before today
    def open_positions(self) -> dict[str, Decimal]: ...
    def close_only(self, day: date) -> None: ...                    # stop new positions, if the broker can
    def lock(self, day: date) -> None: ...                          # raises if it did not work
    def locked(self, day: date) -> bool: ...


class Refused(Exception):
    """The promise or order was not accepted. The message is safe to show."""


def loosened(old: Rules, new: Rules) -> list[str]:
    """Limits that were removed or made easier."""
    pairs = [(n, getattr(old, n), getattr(new, n)) for n in NAMES]
    return [n for n, a, b in pairs if a is not None and (b is None or b > a)]


def to_json(r: Rules) -> dict:
    return {n: None if getattr(r, n) is None else str(getattr(r, n)) for n in NAMES}


def from_json(d: dict) -> Rules:
    kinds = {"max_losses": int, "max_daily_loss": Decimal, "max_trades": int, "stop_time": time.fromisoformat}
    return Rules(**{n: None if d.get(n) is None else kinds[n](d[n]) for n in NAMES})


def clean(f: Fill) -> Fill:
    """Refuse a fill we cannot read, before it reaches the log."""
    side = str(f.side).strip().lower()
    qty, price = Decimal(str(f.qty)), Decimal(str(f.price))
    if side not in ("buy", "sell") or not qty.is_finite() or not price.is_finite() or qty <= 0 or price < 0:
        raise ValueError("bad fill")
    if f.at.tzinfo:
        f_at = f.at.astimezone(IST).replace(tzinfo=None)
    else:
        f_at = f.at
    return Fill(str(f.symbol).strip(), side, qty, price, f_at)


@dataclass
class Exit:
    """One go at reducing a position. Part-fills of the same exit stay together."""
    symbol: str
    opened: datetime
    at: datetime
    pnl: Decimal


@dataclass
class Account:
    net: dict[str, Decimal] = field(default_factory=dict)
    exits: list[Exit] = field(default_factory=list)
    entries: list[datetime] = field(default_factory=list)
    adds: list[tuple[str, datetime]] = field(default_factory=list)   # fills that opened or grew a position
    sold_first: bool = False                                         # a sold option: outside this version
    hit: tuple[datetime, str] | None = None

    @property
    def result(self) -> Decimal:
        return sum((e.pnl for e in self.exits), Decimal(0))


def account(day: date, fills: list[tuple[str, Fill]], rules: Rules | None = None) -> Account:
    """Booked profit and loss at average cost, on every exit, even if the position never goes flat."""
    a, pos, going = Account(), {}, {}       # pos: symbol -> [net, average price, opened]
    for uid, f in sorted(fills, key=lambda x: (x[1].at, len(x[0]), x[0])):
        left, today = f.qty if f.side == "buy" else -f.qty, f.at.date() == day
        while left:
            net, avg, opened = pos.get(f.symbol, (Decimal(0), Decimal(0), f.at))
            if net * left >= 0:                                     # opens or grows
                if today:
                    a.adds.append((uid, f.at))
                    if net == 0:
                        a.entries.append(f.at)
                        a.sold_first |= left < 0
                pos[f.symbol] = (net + left, (avg * abs(net) + f.price * abs(left)) / abs(net + left),
                                 opened if net else f.at)
                going.pop(f.symbol, None)
                left = Decimal(0)
            else:                                                   # reduces
                step = min(abs(left), abs(net)) * (1 if left > 0 else -1)
                if today:
                    e = going.get(f.symbol)
                    if e is None:
                        e = going[f.symbol] = Exit(f.symbol, opened, f.at, Decimal(0))
                        a.exits.append(e)
                    e.pnl, e.at = e.pnl + (f.price - avg) * -step, f.at
                net, left = net + step, left - step
                if net:
                    pos[f.symbol] = (net, avg, opened)
                else:
                    pos.pop(f.symbol); going.pop(f.symbol, None)
        if rules and today and not a.hit:
            losses, r = sum(e.pnl < 0 for e in a.exits), rules
            flat = not any(p[2].date() == day for p in pos.values())
            if r.max_losses and not a.sold_first and losses >= r.max_losses:
                a.hit = f.at, f"{losses} losing trades"
            elif r.max_daily_loss and a.result <= -r.max_daily_loss:
                a.hit = f.at, f"day's loss reached ₹{-a.result:,.0f}"
            elif r.max_trades and (len(a.entries) > r.max_trades or len(a.entries) == r.max_trades and flat):
                a.hit = f.at, f"{len(a.entries)} trades done"
    a.net = {s: p[0] for s, p in pos.items()}
    return a


class Log:
    """Append-only. The same uid is written once, so a repeated broker message counts once."""

    def __init__(self, path=":memory:"):
        self.db, self.guard = sqlite3.connect(path, check_same_thread=False), threading.RLock()
        with self.guard, self.db:
            self.db.execute("create table if not exists events("
                            "id integer primary key, day text, at text, kind text, uid text, data text,"
                            "unique(day, uid))")

    def add(self, day: date, at: datetime, kind: str, uid: str | None = None, **data) -> bool:
        with self.guard, self.db:
            return self.db.execute("insert or ignore into events(day, at, kind, uid, data) values(?,?,?,?,?)",
                                   (str(day), at.isoformat(), kind, uid, json.dumps(data, ensure_ascii=False))
                                   ).rowcount == 1

    def read(self, day: date) -> list[tuple[datetime, str, dict]]:
        with self.guard:
            rows = self.db.execute("select at, kind, data from events where day=? order by id", (str(day),)).fetchall()
        return [(datetime.fromisoformat(a), k, json.loads(d)) for a, k, d in rows]


class Day:
    close = MARKET_CLOSE                         # a real day can run later: commodities trade into the night

    def __init__(self, day: date, log: Log, broker: Broker, ring: Callable[[dict], None] = lambda hit: None):
        self.day, self.log, self.broker, self.ring = day, log, broker, ring
        self.guard = threading.RLock()
        self.seen: datetime | None = None       # when we last heard from the broker and it all added up
        self.open_result: Callable[[], Decimal] | None = None      # profit or loss of what is still open, if prices are known

    # ---- reading
    def _last(self, *kinds):
        return next(((at, k, d) for at, k, d in reversed(self.log.read(self.day)) if k in kinds), None)

    @property
    def rules(self) -> Rules | None:
        found = self._last("promise")
        return from_json(found[2]["rules"]) if found else None

    def fresh(self, now: datetime) -> bool:
        return self.seen is not None and now - self.seen <= STALE

    def state(self, now: datetime) -> str:
        step = self._last("limit_hit", "waiting", "lock_failed", "locked", "lock_lost")
        if step:
            return {"locked": "locked", "waiting": "close_first"}.get(step[1], "locking")
        if now.date() > self.day or now.time() >= self.close:
            return "over"
        if self.day.weekday() >= 5 and not self.broker.practice:
            return "holiday"
        if not self._last("promise"):
            return "promise_needed"
        return "watching" if self.fresh(now) else "not_watching"

    # ---- the promise
    def promise(self, rules: Rules, now: datetime, said: str = "", why: str = "", recording: str | None = None) -> None:
        with self.guard:
            if now.date() != self.day:
                raise Refused("Yeh aaj ka din nahi hai.")
            if self._last("limit_hit"):
                raise Refused("Limit lag chuki hai. Ab promise nahi badlega.")
            if rules.stop_time and not MARKET_OPEN < rules.stop_time < self.close:
                raise Refused("Rukne ka time 9:15 aur 3:30 ke beech hona chahiye." if self.close == MARKET_CLOSE else "Rukne ka time subah 9:15 ke baad ka hona chahiye.")
            if rules.stop_time and rules.stop_time <= now.time():
                raise Refused("Yeh samay nikal chuka hai. Aage ka samay boliye.")
            old = self.rules
            if old and (now.time() >= MARKET_OPEN or getattr(self.broker, "orders", None)) and loosened(old, rules):
                raise Refused("Market khulne ke baad limit sirf kam ho sakti hai, zyada nahi.")
            self.log.add(self.day, now, "promise", rules=to_json(rules), said=said, why=why, recording=recording)

    # ---- watching. Call this on every broker message and every few seconds.
    def tick(self, now: datetime) -> str:
        with self.guard:
            if now.date() == self.day:
                try:
                    self._tick(now)
                except LogError:            # cannot write: `seen` is not moved, so we say "not watching"
                    pass
            return self.state(now)

    def _tick(self, now: datetime) -> None:
        r = self.rules
        if not r or self.state(now) == "holiday":
            return
        closed = now.time() >= self.close
        if r.stop_time and not closed and now.time() >= r.stop_time:     # needs no broker
            self._hit(now, datetime.combine(self.day, r.stop_time), f"past {r.stop_time:%H:%M}")
        try:
            new = [(uid, clean(f)) for uid, f in self.broker.fills(self.day)]
            carried = [clean(f) for f in self.broker.carried(self.day)]
            still_open = {s: Decimal(q) for s, q in self.broker.open_positions().items() if q}
        except Exception as e:                   # any broker trouble must show, never look like calm
            return self._feed(now, "feed_down", type(e).__name__)
        self.log.add(self.day, now, "carried", "carried", fills=[self._pack(f) for f in carried])
        for uid, f in new:
            self.log.add(self.day, f.at, "fill", "fill:" + uid, order=uid, **self._pack(f))
        a = self.account(r)
        if a.net != still_open:                  # a fill is missing or late: wait, do not guess
            return self._feed(now, "feed_down", "numbers do not match yet")
        self._feed(now, "feed_up")
        self.seen = now
        if a.hit and not closed:
            self._hit(now, *a.hit)
        elif r.max_daily_loss and self.open_result and not closed and (total := a.result + min(Decimal(0), self.open_result())) <= -r.max_daily_loss:
            self._hit(now, now, f"day's loss reached ₹{-total:,.0f}, with the open trade")     # holding on does not hide a loss
        hit = self._last("limit_hit")
        if not hit:
            return
        self._ring(now, "call:0")                # also covers a crash between the hit and the call
        late = [uid for uid, at in a.adds if at > datetime.fromisoformat(hit[2]["hit_at"])]
        for uid in late:
            self._ring(now, "call:" + uid)
        self._lock(now, still_open)

    def _feed(self, now, kind, why="") -> None:
        last = self._last("feed_down", "feed_up")
        if (last[1] if last else "feed_up") != kind:
            self.log.add(self.day, now, kind, why=why)

    def _hit(self, now, at, why) -> None:
        if self.log.add(self.day, now, "limit_hit", "limit_hit", hit_at=at.isoformat(), why=why):
            self._ring(now, "call:0")

    def _step(self, now, kind, **data) -> None:
        last = self._last("limit_hit", "waiting", "lock_failed", "locked", "lock_lost")
        if last[1] != kind:
            self.log.add(self.day, now, kind, **data)

    def _lock(self, now, still_open) -> None:
        try:
            if self._last("limit_hit", "waiting", "lock_failed", "locked", "lock_lost")[1] == "locked":
                if self.broker.locked(self.day):
                    return
                self._step(now, "lock_lost")
            self.broker.close_only(self.day)
            if still_open:
                return self._step(now, "waiting", symbols=sorted(still_open))
            if not self.broker.locked(self.day):
                self.broker.lock(self.day)
            if not self.broker.locked(self.day):
                raise RuntimeError("lock not confirmed")
        except LogError:
            raise
        except Exception as e:                   # say so and try again on the next tick
            return self._step(now, "waiting" if still_open else "lock_failed", why=type(e).__name__)
        self._step(now, "locked")

    def _ring(self, now, uid) -> None:
        if not self.log.add(self.day, now, "call", uid):
            return
        hit, p = self._last("limit_hit")[2], self._last("promise")[2]
        call = {"at": hit["hit_at"][11:16], "why": hit["why"], "said": p["said"], "reason": p["why"],
                "recording": p["recording"], "again": uid != "call:0"}

        def go():
            try:
                self.ring(call)
            except Exception as e:
                self.log.add(self.day, now, "call_failed", why=type(e).__name__)
        threading.Thread(target=go, daemon=True).start()     # a slow call must not delay the lock

    # ---- numbers
    @staticmethod
    def _pack(f: Fill) -> dict:
        return {"symbol": f.symbol, "side": f.side, "qty": str(f.qty), "price": str(f.price), "when": f.at.isoformat()}

    def account(self, rules: Rules | None = None) -> Account:
        make = lambda d: Fill(d["symbol"], d["side"], Decimal(d["qty"]), Decimal(d["price"]), datetime.fromisoformat(d["when"]))
        fills = []
        for _, k, d in self.log.read(self.day):
            if k == "fill":
                fills.append((d["order"], make(d)))
            elif k == "carried":
                fills += [("", make(x)) for x in d["fills"]]
        return account(self.day, fills, rules)

    def hisaab(self) -> dict:
        a, hit = self.account(), self._last("limit_hit")
        at = datetime.fromisoformat(hit[2]["hit_at"]) if hit else None
        return {"trades": len(a.entries), "losses": sum(e.pnl < 0 for e in a.exits), "result": a.result,
                "limit_at": at and f"{at:%H:%M}", "why": hit and hit[2]["why"],
                "late_trades": sum(bool(at and t > at) for t in a.entries),
                "late_result": sum((e.pnl for e in a.exits if at and e.opened > at), Decimal(0)),
                "locked": bool(self._last("locked")), "sold_first": a.sold_first,
                "missed_watching": any(k == "feed_down" for _, k, _ in self.log.read(self.day))}


class PracticeBroker:
    """Pretend money, for demos and for days when the market is closed. Kept on disk like a real one."""
    practice = True

    def __init__(self, path=":memory:"):
        self.db, self.guard = sqlite3.connect(path, check_same_thread=False), threading.RLock()
        with self.guard, self.db:
            self.db.execute("create table if not exists orders(id integer primary key, symbol, side, qty, price, at)")
            self.db.execute("create table if not exists locks(day text, kind text, primary key(day, kind))")

    def _has(self, day, kind) -> bool:
        with self.guard:
            return bool(self.db.execute("select 1 from locks where day=? and kind=?", (str(day), kind)).fetchone())

    def _set(self, day, kind) -> None:
        with self.guard, self.db:
            self.db.execute("insert or ignore into locks values(?,?)", (str(day), kind))

    def place(self, symbol: str, side: str, qty, price, at: datetime) -> str:
        f = clean(Fill(symbol, side, qty, price, at))
        with self.guard:
            if self.locked(at.date()):
                raise Refused("Aaj ke liye band hai. Kal milte hain.")
            held = self.open_positions().get(f.symbol, Decimal(0))
            if f.side == "sell" and f.qty > held:
                raise Refused("Pehla version sirf option khareedne walon ke liye hai.")
            if f.side == "buy" and self._has(at.date(), "close_only"):
                raise Refused("Limit lag chuki hai. Ab sirf band kar sakte hain.")
            return self._save(f)

    def _save(self, f: Fill) -> str:
        with self.db:
            return str(self.db.execute("insert into orders(symbol, side, qty, price, at) values(?,?,?,?,?)",
                                       (f.symbol, f.side, str(f.qty), str(f.price), f.at.isoformat())).lastrowid)

    def _all(self) -> list[tuple[str, Fill]]:
        with self.guard:
            rows = self.db.execute("select id, symbol, side, qty, price, at from orders order by id").fetchall()
        return [(str(i), Fill(s, d, Decimal(q), Decimal(p), datetime.fromisoformat(a))) for i, s, d, q, p, a in rows]

    def fills(self, day):
        return [(i, f) for i, f in self._all() if f.at.date() == day]

    def carried(self, day):
        before = [(i, f) for i, f in self._all() if f.at.date() < day]
        still = account(day, before).net
        return [f for _, f in before if f.symbol in still]

    def open_positions(self):
        return account(date.min, self._all()).net

    def close_only(self, day):
        self._set(day, "close_only")

    def lock(self, day):
        if self.open_positions():
            raise Refused("Pehle position band karein.")
        self._set(day, "locked")

    def locked(self, day):
        return self._has(day, "locked")


class MemoryLog(Log):
    """The same log without a file. `rows` can be handed to the visitor and brought back."""

    def __init__(self, rows=()):
        self.rows = [list(x) for x in rows]

    def add(self, day, at, kind, uid=None, **data):
        if uid is not None and any(x[0] == str(day) and x[3] == uid for x in self.rows):
            return False
        self.rows.append([str(day), at.isoformat(), kind, uid, json.loads(json.dumps(data))])
        return True

    def read(self, day):
        return [(datetime.fromisoformat(a), k, d) for x, a, k, _, d in self.rows if x == str(day)]


class MemoryBroker(PracticeBroker):
    def __init__(self, orders=(), flags=()):
        self.guard, self.orders, self.flags = threading.RLock(), [list(x) for x in orders], {tuple(x) for x in flags}

    def _has(self, day, kind):
        return (str(day), kind) in self.flags

    def _set(self, day, kind):
        self.flags.add((str(day), kind))

    def _save(self, f):
        self.orders.append([f.symbol, f.side, str(f.qty), str(f.price), f.at.isoformat()])
        return str(len(self.orders))

    def _all(self):
        return [(str(i), Fill(s, d, Decimal(q), Decimal(p), datetime.fromisoformat(a)))
                for i, (s, d, q, p, a) in enumerate(self.orders, 1)]


def demo() -> None:
    """A made-up morning, start to lock."""
    d = date(2026, 12, 28)
    at = lambda s: datetime.combine(d, time.fromisoformat(s))
    b = PracticeBroker()
    day = Day(d, Log(), b)
    show = lambda s, text: print(f"{s}  {text:<52} [{day.tick(at(s))}]")
    print("PRACTICE DAY, pretend money\n")
    day.promise(Rules(max_losses=2), at("09:00"), "Agar do loss hue, toh main band karunga")
    show("09:00", "Promise: do loss ke baad band")
    for s, sym, side, price, text in (("09:30", "NIFTY CE", "buy", 100, "Bought"), ("09:41", "NIFTY CE", "sell", 80, "Sold, first loss"),
                                      ("10:02", "NIFTY PE", "buy", 90, "Bought"), ("10:05", "BANKNIFTY CE", "buy", 200, "Bought one more"),
                                      ("10:20", "NIFTY PE", "sell", 60, "Sold, second loss. Limit hit, call starts")):
        b.place(sym, side, 75, price, at(s)); show(s, text)
    for s, what, job in (("10:21", "Tries to change the promise", lambda: day.promise(Rules(max_losses=5), at("10:21"))),
                         ("10:22", "“Bas ek aur”", lambda: b.place("NIFTY CE", "buy", 75, 50, at("10:22")))):
        try:
            job()
        except Refused as e:
            print(f"{s}  {what}: {e}")
    b.place("BANKNIFTY CE", "sell", 75, 205, at("10:24")); show("10:24", "Closes the last position himself")
    try:
        b.place("NIFTY CE", "buy", 75, 50, at("10:31"))
    except Refused as e:
        print(f"10:31  “Bas ek aur” again: {e}")


if __name__ == "__main__":
    demo()
