"""Reads past trades and finds when a daily limit was reached."""
from __future__ import annotations

import csv
from collections import defaultdict
from dataclasses import dataclass, field
from datetime import date, datetime, time
from decimal import Decimal, InvalidOperation


@dataclass(frozen=True)
class Rules:
    max_losses: int | None = None        # stop after this many losing trades in a day
    max_daily_loss: Decimal | None = None  # stop once realised loss reaches this (rupees)
    max_trades: int | None = None        # stop after this many completed trades
    stop_time: time | None = None        # no new trades from this time

    def __post_init__(self):
        for name in ("max_losses", "max_daily_loss", "max_trades"):
            value = getattr(self, name)
            if value is not None and value <= 0:
                raise ValueError(f"{name} must be more than zero")
        if all(v is None for v in (self.max_losses, self.max_daily_loss,
                                   self.max_trades, self.stop_time)):
            raise ValueError("No rule found. Set at least one.")



@dataclass(frozen=True)
class Fill:
    symbol: str
    side: str
    qty: Decimal
    price: Decimal
    at: datetime


@dataclass(frozen=True)
class Trade:
    """One position from flat back to flat. Partial fills count as one trade."""
    symbol: str
    opened: datetime
    closed: datetime
    pnl: Decimal
    adds: tuple[datetime, ...] = ()      # times the open position was made bigger


@dataclass
class DayResult:
    day: date
    trades: list[Trade]
    stopped_at: datetime | None
    reason: str | None
    after_stop: list[Trade]

    @property
    def actual(self) -> Decimal:
        return sum((t.pnl for t in self.trades), Decimal(0))

    @property
    def after_stop_pnl(self) -> Decimal:
        return sum((t.pnl for t in self.after_stop), Decimal(0))

    @property
    def added_after(self) -> int:
        """Averaging into an already open position after the stop also breaks the rule."""
        if self.stopped_at is None:
            return 0
        return sum(a > self.stopped_at for t in self.trades if t not in self.after_stop
                   for a in t.adds)

    @property
    def broken(self) -> bool:
        return bool(self.after_stop or self.added_after)


@dataclass
class Book:
    trades: list[Trade] = field(default_factory=list)
    overnight: list[Trade] = field(default_factory=list)
    still_open: list[str] = field(default_factory=list)


NEEDED = {"symbol", "trade_type", "quantity", "price", "order_execution_time"}


def read_tradebook(path) -> list[Fill]:
    """Read a tradebook CSV with Zerodha Console column names."""
    fills = []
    with open(path, newline="", encoding="utf-8-sig") as f:
        reader = csv.DictReader(f)
        missing = NEEDED - set(reader.fieldnames or [])
        if missing:
            raise ValueError("Missing columns: " + ", ".join(sorted(missing)))
        for line, row in enumerate(reader, start=2):
            try:
                side = row["trade_type"].strip().lower()
                qty, price = Decimal(row["quantity"]), Decimal(row["price"])
                at = datetime.fromisoformat(row["order_execution_time"].strip())
            except (InvalidOperation, ValueError, AttributeError, TypeError) as e:
                raise ValueError(f"Line {line} could not be read: {e}") from e
            if side not in ("buy", "sell") or not (qty.is_finite() and price.is_finite()) or qty <= 0:
                raise ValueError(f"Line {line}: bad trade_type or quantity")
            # Tradebook times are Indian market time; drop any offset label.
            fills.append(Fill(row["symbol"].strip(), side, qty, price, at.replace(tzinfo=None)))
    return sorted(fills, key=lambda x: x.at)


def build_trades(fills: list[Fill]) -> Book:
    """Turn fills into flat-to-flat trades. Handles shorts, scaling and flips."""
    book = Book()
    # symbol -> [net quantity, cash flow, time opened, times added]
    pos: dict[str, list] = {}
    for f in fills:
        left = f.qty if f.side == "buy" else -f.qty
        while left:
            net, cash, opened, adds = pos.get(f.symbol, [Decimal(0), Decimal(0), f.at, ()])
            closing = net * left < 0
            step = left
            if closing and abs(left) > abs(net):
                step = -net  # close first, the rest opens a new position
            net, cash, left = net + step, cash - step * f.price, left - step
            if net == 0:
                pos.pop(f.symbol, None)
                trade = Trade(f.symbol, opened, f.at, cash, adds)
                same_day = opened.date() == f.at.date()
                (book.trades if same_day else book.overnight).append(trade)
            else:
                if not closing and f.at > opened:
                    adds += (f.at,)
                pos[f.symbol] = [net, cash, opened, adds]
    book.still_open = sorted(pos)
    book.trades.sort(key=lambda t: t.closed)
    return book


def replay_day(day: date, trades: list[Trade], rules: Rules) -> DayResult:
    """Find when the rules said stop, and which trades were opened after that."""
    trades = sorted(trades, key=lambda t: t.closed)
    stop = reason = None
    losses, realised = 0, Decimal(0)
    counted = 0
    for i, t in enumerate(trades, start=1):
        realised += t.pnl
        losses += t.pnl < 0
        if rules.max_losses is not None and losses >= rules.max_losses:
            reason = f"{losses} losing trades"
        elif rules.max_daily_loss is not None and realised <= -rules.max_daily_loss:
            reason = f"day's loss reached ₹{-realised:,.0f}"
        elif rules.max_trades is not None and i >= rules.max_trades:
            reason = f"{i} trades done"
        if reason:
            stop, counted = t.closed, i
            break
    if rules.stop_time is not None:
        cutoff = datetime.combine(day, rules.stop_time)
        last = max((x for t in trades for x in (t.opened, *t.adds)), default=cutoff)
        if (stop is None and last >= cutoff) or (stop is not None and cutoff < stop):
            stop, counted = cutoff, 0
            reason = f"past {rules.stop_time:%H:%M}"
    after = [] if stop is None else [t for t in trades[counted:] if t.opened >= stop]
    return DayResult(day, trades, stop, reason, after)


def replay(book: Book, rules: Rules) -> list[DayResult]:
    days = defaultdict(list)
    for t in book.trades:
        days[t.closed.date()].append(t)
    return [replay_day(d, ts, rules) for d, ts in sorted(days.items())]
