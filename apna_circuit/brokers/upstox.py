"""Upstox's test server. Format: upstox.com/developer and their own Python package 2.33, read on 27 Dec 2026.

It only takes, changes and cancels orders. It does not give trades back, so nothing can be counted from it. The page says so.
`fill()` is ready for the day it does. It follows their documents and has not met a real reply.
"""
from decimal import Decimal

from .base import Broker, Fill, when


class Upstox(Broker):
    kind, name, setting, reads = "upstox", "Upstox", "UPSTOX_SANDBOX_TOKEN", False
    server, trades = "https://api-sandbox.upstox.com", "/v2/order/trades/get-trades-for-day"
    note = "Upstox ka Sandbox order leta hai, par trade wapas nahi dikhata. Isliye yahan ginti nahi ho sakti. Yahan sirf jod ki jaanch hoti hai."
    COUNTED = {"NSE", "BSE", "NFO", "BFO"}

    def headers(self, token):
        return {"Authorization": f"Bearer {token}"}

    def fill(self, r):
        part = r.get("trade_id")
        return Fill(str(r["order_id"]), str(part) if part else None, when(r.get("exchange_timestamp"), r.get("order_timestamp")), str(r.get("trading_symbol") or r.get("tradingsymbol") or "Trade"),
                    (str(r["exchange"]), str(r["instrument_token"]), str(r.get("product"))), str(r["transaction_type"]).upper(), Decimal(str(r["quantity"])), Decimal(str(r["average_price"])), r["exchange"] in self.COUNTED)

    def order(self, side):
        return "/v3/order/place", {"json": {"quantity": 1, "product": "I", "validity": "DAY", "price": 0, "instrument_token": "NSE_EQ|INE669E01016", "order_type": "MARKET", "transaction_type": side,
                                            "disclosed_quantity": 0, "trigger_price": 0, "is_amo": False, "slice": False}}

    def order_id(self, reply):
        d = reply["data"]
        return d["order_ids"][0] if d.get("order_ids") else d["order_id"]
