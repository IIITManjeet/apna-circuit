"""Trades straight from the broker, so nobody has to type them.

Two test connections only, and both are made-up money:
  sample   a broker we invented, for anyone to try. No account, no login.
  sandbox  Dhan's own test server. Its token is set on our server by the maker, never typed on the page.

The address below is Dhan's test server. There is no address of the real one in this file, so this code cannot reach a real account.
"""
from __future__ import annotations

import base64
import json
import os
import threading
import time as clock
from datetime import datetime
from decimal import Decimal, InvalidOperation

import requests

TEST_SERVER = "https://sandbox.dhan.co/v2"
KINDS = ("sample", "sandbox")
COUNTED = {"NSE_EQ", "BSE_EQ", "NSE_FNO", "BSE_FNO"}          # elsewhere one unit is not one rupee per point, so we do not guess
MOST = 9_999_999


class BrokerError(Exception):
    """The broker did not answer, or its answer made no sense. Never shown as a calm day."""


def token() -> str:
    return os.environ.get("DHAN_SANDBOX_TOKEN", "").strip()


def client_id(tok: str) -> str:
    """Set by hand, or read from inside the token itself."""
    if given := os.environ.get("DHAN_SANDBOX_CLIENT_ID", "").strip():
        return given
    try:
        body = tok.split(".")[1]
        return str(json.loads(base64.urlsafe_b64decode(body + "=" * (-len(body) % 4))).get("dhanClientId") or "")
    except (IndexError, ValueError, AttributeError):
        return ""


def _call(how: str, path: str, **kw):
    tok = token()
    if not tok:
        raise BrokerError("no token")
    try:
        r = requests.request(how, TEST_SERVER + path, headers={"access-token": tok, "client-id": client_id(tok), "Accept": "application/json"}, timeout=(4, 10), allow_redirects=False, **kw)
    except requests.RequestException as e:
        raise BrokerError(type(e).__name__) from None         # never the request itself: it holds the token
    if not 200 <= r.status_code < 300:
        raise BrokerError("token" if r.status_code in (401, 403) else f"status {r.status_code}")
    try:
        return r.json()
    except ValueError:
        raise BrokerError("not JSON") from None


_kept, _guard = {}, threading.Lock()


def sandbox() -> list:
    """Today's trade book. Asked at most once in four seconds, however many pages are open."""
    with _guard:
        at, rows = _kept.get("rows", (0, None))
        if rows is None or clock.time() - at > 4:
            rows = _call("get", "/trades")
            rows = rows.get("data") if isinstance(rows, dict) and "data" in rows else rows
            if not isinstance(rows, list):
                raise BrokerError("not a list")
            _kept["rows"] = (clock.time(), rows)
        return rows


def test_order() -> None:
    """One buy and one sell of a single share on Dhan's test server, so there is something to find."""
    for side in ("BUY", "SELL"):
        _call("post", "/orders", json={"dhanClientId": client_id(token()), "transactionType": side, "exchangeSegment": "NSE_EQ", "productType": "INTRADAY", "orderType": "MARKET",
                                       "validity": "DAY", "securityId": "11536", "quantity": 1, "price": 0, "disclosedQuantity": 0, "afterMarketOrder": False})
    with _guard:
        _kept.clear()


POINTS = (10, -15, -20, 8, -12, 6, -18, 14)                    # each made-up trade, in points on one lot of 65


def sample(steps: int) -> list:
    """The first `steps` trades of a made-up day, written the way Dhan writes them."""
    rows = []
    for i in range(steps):
        kind, start = ("CALL", "PUT")[i % 2], 120 + i % 5 * 4
        for j, (side, price) in enumerate((("BUY", start), ("SELL", start + POINTS[i % len(POINTS)]))):
            rows.append({"orderId": f"S{i}{side[0]}", "exchangeTradeId": f"S{i}{side[0]}", "transactionType": side, "exchangeSegment": "NSE_FNO", "productType": "INTRADAY",
                         "tradingSymbol": f"NIFTY {kind}", "securityId": f"sample-{kind}", "tradedQuantity": 65, "tradedPrice": float(price), "exchangeTime": f"2026-01-01 09:{16 + i // 2:02d}:{i % 2 * 30 + j * 10:02d}"})
    return rows


def _when(row: dict) -> str:
    for k in ("exchangeTime", "createTime", "updateTime"):
        text = str(row.get(k) or "")
        for form in ("%Y-%m-%d %H:%M:%S", "%d-%m-%Y %H:%M:%S", "%Y-%m-%dT%H:%M:%S"):
            try:
                return datetime.strptime(text[:19], form).isoformat()
            except ValueError:
                continue
    return ""


def closed(rows: list) -> tuple[list[dict], int, int]:
    """Finished trades, oldest first, how many positions are still open, and how many rows we cannot count.

    A trade runs from no position back to no position, however many orders it took. Its result is before charges.
    """
    seen, fills, skipped = set(), [], 0
    for r in rows:
        try:
            uid = f"{r.get('orderId')}/{r.get('exchangeTradeId')}"
            side, qty, price = str(r["transactionType"]).upper(), Decimal(str(r["tradedQuantity"])), Decimal(str(r["tradedPrice"]))
            where, key = str(r["exchangeSegment"]), (str(r["securityId"]), str(r.get("productType")))
        except (KeyError, TypeError, AttributeError, InvalidOperation):
            raise BrokerError("a trade we cannot read") from None
        if uid in seen:
            continue
        seen.add(uid)
        if not qty.is_finite() or not price.is_finite() or side not in ("BUY", "SELL") or qty < 0 or price < 0:
            raise BrokerError("a trade we cannot read")
        if where not in COUNTED:
            skipped += 1
        elif qty:
            fills.append((_when(r), uid, key, side, qty, price, str(r.get("customSymbol") or r.get("tradingSymbol") or "Trade")[:40]))
    fills.sort(key=lambda f: f[0])
    held, cash, done = {}, {}, []
    for at, uid, key, side, qty, price, name in fills:
        sign, before = (1 if side == "BUY" else -1), held.get(key, Decimal(0))
        closing = min(qty, abs(before)) if before * sign < 0 else Decimal(0)
        cash[key] = cash.get(key, Decimal(0)) - sign * price * (closing or qty)
        held[key] = before + sign * (closing or qty)
        if closing and not held[key]:
            done.append({"id": uid, "name": name, "result": max(-MOST, min(MOST, int(cash.pop(key).to_integral_value())))})
        if closing and (over := qty - closing):                # sold more than was held: the rest opens a new trade the other way
            held[key], cash[key] = held.get(key, Decimal(0)) + sign * over, cash.get(key, Decimal(0)) - sign * price * over
    return done, sum(1 for q in held.values() if q), skipped
