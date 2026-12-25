# Apna Circuit

![Apna Circuit](assets/poster.jpg)

**Limit pata hai. Rukna mushkil hai.**

For traders who know their limit, but can't stop at it.
Being built for the Sarvam Year-End Hackathon. The full demo is coming soon.

## What is here now

The part that reads past trades and finds when a daily limit was reached.

```
python -m apna_circuit sample_trades.csv --losses 2 --max-loss 3000
```

`sample_trades.csv` is made-up data. Your own file needs these columns:
`symbol`, `trade_type`, `quantity`, `price`, `order_execution_time`.

To run the tests:

```
pip install -r requirements.txt
python -m pytest
```

## How trades are counted

- A trade runs from opening a position to fully closing it, so partial fills count once.
- The loss limit uses closed trades only.
- Results are before brokerage, taxes and other charges.
- Overnight trades and positions with no closing trade are left out.

No tips, no market views. Not investment advice.
