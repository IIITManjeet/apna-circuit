"""What every broker must be able to say, in one shape. The rest of the app never sees a broker's own field names.

To add a broker: write one small file with its test address, its settings, `fill()` and `order()`, and list it in __init__.py.

Every address in this folder is a broker's TEST server. No real one is written anywhere here, so this code cannot reach a real account.
"""
from __future__ import annotations

import hashlib
import os
import re
import threading
import time as clock
from dataclasses import dataclass
from datetime import datetime
from decimal import ROUND_FLOOR, Decimal

import requests

MOST = 9_999_999


class BrokerError(Exception):
    """The broker did not answer, or its answer made no sense. Never shown as a calm day."""


@dataclass(frozen=True)
class Fill:
    """One order, or a part of one, that went through."""
    order: str
    id: str | None                                             # the broker's number for this part, if it gives one
    at: str                                                    # ISO time, or "" if the broker did not say
    name: str
    contract: tuple                                            # fills with the same contract open and close the same position
    side: str                                                  # BUY or SELL
    qty: Decimal
    price: Decimal
    counted: bool = True                                       # False where one unit is not one rupee for each point, such as commodity


def when(*texts) -> str:
    """The first of these that is a real time."""
    for text in texts:
        for form in ("%Y-%m-%d %H:%M:%S", "%d-%m-%Y %H:%M:%S", "%d/%m/%Y %H:%M:%S", "%Y-%m-%dT%H:%M:%S", "%d-%b-%Y %H:%M:%S"):
            try:
                at = datetime.strptime(str(text or "").strip()[:20 if "%b" in form else 19], form)
            except ValueError:
                continue
            if at.year > 2000:                                 # some brokers write year 1 when they do not know
                return at.isoformat()
    return ""


class Broker:
    kind = name = server = trades = ""                         # `trades` is the path of today's trade book
    order_field = "order_id"                                   # what the broker calls the order number in a trade
    setting = ""                                               # the name of the server setting that holds the test token
    reads = True                                               # can it give trades back? If not, nothing can be counted, and the page says so
    title = ""                                                 # what the page calls it. Empty: the name and "Sandbox"
    made_up = False                                            # one of ours, with no server behind it
    note = ""                                                  # one plain sentence for the page

    def __init__(self):
        self.kept, self.guard = None, threading.Lock()

    # ---- what each broker fills in
    def headers(self, token: str) -> dict:
        raise NotImplementedError

    def fill(self, row: dict) -> Fill:
        raise NotImplementedError

    def order(self, side: str) -> tuple[str, dict]:
        """The path and body of a small test order."""
        raise NotImplementedError

    def order_id(self, reply) -> str:
        raise NotImplementedError

    # ---- the same for all
    def token(self) -> str:
        return os.environ.get(self.setting, "").strip()

    def ready(self) -> bool:
        return bool(self.token())

    def call(self, how: str, path: str, **kw):
        token = self.token()
        if not re.fullmatch(r"[\w.\-]{8,4000}", token, re.A):
            raise BrokerError("token")
        try:
            r = requests.request(how, self.server + path, headers={"Accept": "application/json", **self.headers(token)}, timeout=(4, 8), allow_redirects=False, **kw)
        except (requests.RequestException, ValueError) as e:
            raise BrokerError(type(e).__name__) from None      # never the request itself: it holds the token
        if not 200 <= r.status_code < 300:
            raise BrokerError("token" if r.status_code in (401, 403) else f"status {r.status_code}")
        if len(getattr(r, "content", b"")) > 3_000_000:
            raise BrokerError("too long")
        try:
            d = r.json()
        except (ValueError, RecursionError):
            raise BrokerError("not JSON") from None
        if isinstance(d, dict) and str(d.get("status", "")).lower() in ("failure", "failed", "error"):
            raise BrokerError("failure")
        return d

    def book(self, orders: list) -> list[Fill]:
        """The fills of these orders only. Everyone shares one test account, so each visitor sees only what they sent.

        The trade book is asked at most once in four seconds, and after trouble once in eight, however many pages are open.
        """
        if not self.reads or not orders:
            return []
        if not self.guard.acquire(timeout=3):
            raise BrokerError("busy")
        try:
            at, rows = self.kept or (0, None)
            if rows is None or clock.time() - at > (8 if isinstance(rows, BrokerError) else 4):
                try:
                    rows = self.call("get", self.trades)
                    rows = rows.get("data") if isinstance(rows, dict) and "data" in rows else rows
                    if not isinstance(rows, list) or not all(isinstance(r, dict) for r in rows):
                        raise BrokerError("not a list")
                except BrokerError as e:
                    rows = e
                self.kept = (clock.time(), rows)
        finally:
            self.guard.release()
        if isinstance(rows, BrokerError):
            raise BrokerError(str(rows))
        if any(r.get(self.order_field) in (None, "") for r in rows):      # we could not tell whose trade it is, so this is trouble and not a calm day
            raise BrokerError("a trade without an order number")
        return [self.read(r) for r in rows if str(r[self.order_field]) in orders]

    def read(self, row: dict) -> Fill:
        """A row in the broker's words, checked and turned into a Fill."""
        try:
            f = self.fill(row)
            if f.side not in ("BUY", "SELL") or not f.order or not f.qty.is_finite() or not f.price.is_finite() or not 0 <= f.qty < 10**9 or not 0 <= f.price < 10**9:
                raise ValueError
            return f
        except (KeyError, TypeError, AttributeError, ValueError, ArithmeticError):
            raise BrokerError("a trade we cannot read") from None

    def test_order(self) -> list:
        """One buy and one sell of a single share on the test server. Gives back the order ids."""
        ids = []
        for side in ("BUY", "SELL"):
            for again in (True, False):
                try:
                    path, body = self.order(side)
                    uid = str(self.order_id(self.call("post", path, **body)) or "")
                    break
                except BrokerError as e:
                    if not again or str(e) == "token":
                        raise
                except (KeyError, IndexError, TypeError, AttributeError):
                    raise BrokerError("no order id") from None
            if not re.fullmatch(r"[\w\-]{1,60}", uid, re.A):
                raise BrokerError("no order id")
            ids.append(uid)
        self.kept = None
        return ids


def closed(fills: list[Fill]) -> tuple[list[dict], int, int]:
    """Finished trades, oldest first, how many positions are still open, and how many fills we cannot count. The same for every broker.

    A trade runs from no position back to no position, however many orders it took. Its result is before charges, in whole rupees.
    A part of a loss is rounded up to the next rupee, so that a loss never becomes nothing.
    """
    seen, use, skipped = set(), [], 0
    for f in fills:
        uid = f"{f.order}/{f.id}" if f.id else f"{f.order}/{f.at}/{f.qty}/{f.price}"
        if f.id and uid in seen:                               # without a number, two equal parts are two fills, not a repeat
            continue
        seen.add(uid)
        if not f.counted:
            skipped += 1
        elif f.qty:
            use.append(((f.at, int(f.order) if f.order.isdecimal() else 0, int(f.id) if str(f.id or "").isdecimal() else 0, uid), uid, f))
    use.sort(key=lambda x: x[0])                                # same second: the smaller order number first
    held, cash, done, began, starts = {}, {}, [], {}, {}

    def begin(key, f):                                         # a trade is known by the order that opened it: later parts, or parts in another order, are the same trade
        n = starts[key, f.order] = starts.get((key, f.order), 0) + 1
        began[key] = hashlib.sha256(f"{key}/{f.order}/{n}".encode()).hexdigest()[:12]
    for _, uid, f in use:
        sign, before, key = (1 if f.side == "BUY" else -1), held.get(f.contract, Decimal(0)), f.contract
        closing = min(f.qty, abs(before)) if before * sign < 0 else Decimal(0)
        if not before:
            begin(key, f)
        cash[key] = cash.get(key, Decimal(0)) - sign * f.price * (closing or f.qty)
        held[key] = before + sign * (closing or f.qty)
        if closing and not held[key]:
            done.append({"id": began[key], "at": f.at, "name": f.name[:40], "result": max(-MOST, min(MOST, int(cash.pop(key).to_integral_value(ROUND_FLOOR))))})
        if closing and (over := f.qty - closing):              # sold more than was held: the rest opens a new trade the other way
            begin(key, f)
            held[key], cash[key] = held.get(key, Decimal(0)) + sign * over, cash.get(key, Decimal(0)) - sign * f.price * over
    return done, sum(1 for q in held.values() if q), skipped
