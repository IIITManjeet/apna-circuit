"""A broker we invented, for anyone to try. No account and no login. Its trades use the same shape and the same counting as the others."""
from decimal import Decimal

from .base import Broker, Fill


class Sample(Broker):
    kind, name, title, made_up = "sample", "Sample", "Sample broker", True
    POINTS = (10, -15, -20, 8, -12, 6, -18, 14)                # each made-up trade, in points on one lot of 65
    ENDS = 40

    def ready(self):
        return True

    def day(self, steps: int) -> list[Fill]:
        """The first `steps` trades of a made-up day."""
        out = []
        for i in range(steps):
            kind, start = ("CALL", "PUT")[i % 2], 120 + i % 5 * 4
            for j, (side, price) in enumerate((("BUY", start), ("SELL", start + self.POINTS[i % len(self.POINTS)]))):
                out.append(Fill(str(2 * i + j), "1", f"2026-01-01T09:{16 + i // 2:02d}:{i % 2 * 30 + j * 10:02d}", f"NIFTY {kind}", ("sample", kind), side, Decimal(65), Decimal(price)))
        return out
