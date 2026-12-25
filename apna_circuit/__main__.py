"""Try a daily limit on past trades: python -m apna_circuit sample_trades.csv --losses 2"""
import argparse
from decimal import Decimal

from .engine import Rules, build_trades, read_tradebook, replay

p = argparse.ArgumentParser(prog="apna_circuit", description="Try a daily limit on past trades.")
p.add_argument("file")
p.add_argument("--losses", type=int, help="losing trades allowed in a day")
p.add_argument("--max-loss", type=Decimal, help="loss allowed in a day, in rupees")
a = p.parse_args()
try:
    rules = Rules(max_losses=a.losses, max_daily_loss=a.max_loss)
    book = build_trades(read_tradebook(a.file))
except (OSError, ValueError) as e:
    raise SystemExit(str(e))
for d in replay(book, rules):
    print(f"{d.day}  {len(d.trades)} trades, result {d.actual:,.0f}")
    if d.stopped_at:
        print(f"    limit reached at {d.stopped_at:%H:%M} ({d.reason}), {len(d.after_stop)} more trades after it")
print("Before charges. Past trades only, not investment advice.")
