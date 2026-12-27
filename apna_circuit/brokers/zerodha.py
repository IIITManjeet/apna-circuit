"""Zerodha's Kite Connect test server. Format: kite.trade/docs/connect/v3 (sandbox, orders), read on 27 Dec 2026.

Zerodha's staff wrote in November 2026 that this server was not open to users yet. So this file follows the documents and has not met the server.
It takes only LIMIT orders near the last price, so the price is asked first.
"""
import os
from decimal import Decimal

from .base import Broker, BrokerError, Fill, when


class Zerodha(Broker):
    kind, name, setting = "zerodha", "Zerodha", "ZERODHA_SANDBOX_TOKEN"
    server, trades = "https://sandbox.kite.trade/oms", "/trades"
    COUNTED, SHARE = {"NSE", "BSE", "NFO", "BFO"}, "NSE:INFY"

    def headers(self, token):
        return {"X-Kite-Version": "3", "Authorization": f"token {os.environ.get('ZERODHA_SANDBOX_KEY', '').strip() or 'sandboxdemo'}:{token}"}      # their shared demo app

    def fill(self, r):
        part = r.get("trade_id")
        return Fill(str(r["order_id"]), str(part) if part else None, when(r.get("fill_timestamp"), r.get("exchange_timestamp")), str(r.get("tradingsymbol") or "Trade"),
                    (str(r["exchange"]), str(r.get("instrument_token") or r["tradingsymbol"]), str(r.get("product"))), str(r["transaction_type"]).upper(),
                    Decimal(str(r["quantity"] if r.get("quantity") is not None else r["filled"])), Decimal(str(r["average_price"])), r["exchange"] in self.COUNTED)

    def order(self, side):
        try:
            last = Decimal(str(self.call("get", "/quote/ltp", params={"i": self.SHARE})["data"][self.SHARE]["last_price"]))
            price = round(last * (Decimal("1.01") if side == "BUY" else Decimal("0.99")) * 20) / Decimal(20)      # steps of five paise
        except (KeyError, TypeError, ArithmeticError):
            raise BrokerError("no price") from None
        exchange, symbol = self.SHARE.split(":")
        return "/orders/regular", {"data": {"exchange": exchange, "tradingsymbol": symbol, "transaction_type": side, "order_type": "LIMIT", "price": str(price), "quantity": 1, "product": "MIS", "validity": "DAY"}}

    def order_id(self, reply):
        return reply["data"]["order_id"]
