"""The dummy broker at /broker: a screen of ours where you place pretend trades yourself. Its orders live in your browser, which sends them along.

So anyone can change them. That is fine here: it is pretend money, and it can only touch the dummy day.
"""
from decimal import Decimal

from .base import Broker, BrokerError, Fill, when


class Dummy(Broker):
    kind, name, title, made_up = "dummy", "Dummy", "Dummy broker", True
    note = "Dummy broker mein kharid kar bechiye, phir yahan wapas aaiye. Trade khud gina jaayega."

    def ready(self):
        return True

    def fill(self, r):
        return Fill(str(r["id"]), "1", when(r.get("at")), str(r["symbol"]), ("dummy", str(r["symbol"])), str(r["side"]), Decimal(str(r["qty"])), Decimal(str(r["price"])))

    def given(self, rows) -> list[Fill]:
        if not isinstance(rows, list) or len(rows) > 400:
            raise BrokerError("not a list")
        return [self.read(r) for r in rows]
