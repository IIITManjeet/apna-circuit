"""Dhan's test server. It takes orders and gives trades back. Format: docs.dhanhq.co, read on 27 Dec 2026."""
import base64
import json
import os
from decimal import Decimal

from .base import Broker, Fill, when


class Dhan(Broker):
    kind, name, setting = "dhan", "Dhan", "DHAN_SANDBOX_TOKEN"
    server, trades = "https://sandbox.dhan.co/v2", "/trades"
    note = "Dhan Sandbox mein har order kareeb ₹100 par hota hai, isliye trade barabar nikalta hai. “Aaj sirf do trade” wali limit se call sun sakte hain."
    order_field, COUNTED = "orderId", {"NSE_EQ", "BSE_EQ", "NSE_FNO", "BSE_FNO"}

    def client(self, token: str) -> str:
        """Set by hand, or read from inside the token itself."""
        if given := os.environ.get("DHAN_SANDBOX_CLIENT_ID", "").strip():
            return given
        try:
            body = token.split(".")[1]
            return str(json.loads(base64.urlsafe_b64decode(body + "=" * (-len(body) % 4))).get("dhanClientId") or "")
        except (IndexError, ValueError, AttributeError):
            return ""

    def headers(self, token):
        return {"access-token": token, "client-id": self.client(token)}

    def fill(self, r):
        part = r.get("exchangeTradeId")
        return Fill(str(r["orderId"]), str(part) if part else None, when(r.get("exchangeTime"), r.get("createTime"), r.get("updateTime")), str(r.get("customSymbol") or r.get("tradingSymbol") or "Trade"),
                    (str(r["exchangeSegment"]), str(r["securityId"]), str(r.get("productType"))), str(r["transactionType"]).upper(), Decimal(str(r["tradedQuantity"])), Decimal(str(r["tradedPrice"])), r["exchangeSegment"] in self.COUNTED)

    def order(self, side):
        return "/orders", {"json": {"dhanClientId": self.client(self.token()), "transactionType": side, "exchangeSegment": "NSE_EQ", "productType": "INTRADAY", "orderType": "MARKET",
                                    "validity": "DAY", "securityId": "11536", "quantity": 1, "price": 0, "disclosedQuantity": 0, "afterMarketOrder": False}}

    def order_id(self, reply):
        return reply["orderId"]
