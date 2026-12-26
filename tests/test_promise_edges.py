"""Ways round the promise that a tester found, now closed."""
from datetime import datetime, time

import pytest

from apna_circuit import web
from apna_circuit.day import Refused
from apna_circuit.engine import Rules


def visit(rules, at=(9, 20)):
    v = web.Visit(None, "1.1.1.1")
    v.pending = (rules, "vaada", "", None)
    v.confirm()
    v.jump(datetime.combine(v.today, time(*at)))
    return v


def test_no_new_trade_lands_after_the_stop_time():
    v = visit(Rules(stop_time=time(9, 30)), (9, 29))
    with pytest.raises(Refused, match="band"):
        v.order("NIFTY CE", "buy")
    assert not v.broker.open_positions().get("NIFTY CE") and v.day.state(v.now()) != "watching"


def test_two_trades_means_two():
    v = visit(Rules(max_trades=2))
    v.order("NIFTY CE", "buy"); v.order("NIFTY PE", "buy"); v.order("NIFTY PE", "sell")
    with pytest.raises(Refused, match="2 trade"):
        v.order("NIFTY PE", "buy")
    v.order("NIFTY CE", "sell")
    assert v.day.state(v.now()) in ("locked", "locking")


def test_closing_is_always_allowed():
    v = visit(Rules(stop_time=time(9, 30)), (9, 20))
    v.order("NIFTY CE", "buy")
    v.jump(datetime.combine(v.today, time(9, 40)))
    v.order("NIFTY CE", "sell")
    assert not v.broker.open_positions().get("NIFTY CE")


def test_an_open_loss_counts_towards_the_rupee_limit():
    v = visit(Rules(max_daily_loss=500))
    v.order("NIFTY CE", "buy")
    v.drop("NIFTY CE")                                            # 14 x 65 = 910 down, nothing sold
    assert v.day.state(v.now()) == "close_first" and v.view()["ringing"]
    with pytest.raises(Refused):
        v.order("NIFTY CE", "buy")
    v.order("NIFTY CE", "sell")
    assert v.day.state(v.now()) == "locked"


def test_an_open_gain_never_hides_a_booked_loss():
    v = visit(Rules(max_daily_loss=900))
    v.order("NIFTY CE", "buy"); v.order("NIFTY PE", "buy")
    v.prices["NIFTY PE"] = 200.0; v.drop("NIFTY CE")
    v.order("NIFTY CE", "sell")
    assert v.day.state(v.now()) in ("close_first", "locked")


def test_the_open_loss_is_seen_from_the_browsers_prices():
    first = web.run({"do": "/api/state"}, "1.1.1.1")
    v = web.Visit(first["state"], "1.1.1.1"); v.pending = (Rules(max_daily_loss=500), "vaada", "", None); v.confirm(); v.order("NIFTY CE", "buy")
    out = web.run({"do": "/api/state", "state": v.token(), "prices": {"NIFTY CE": 100}}, "1.1.1.1")
    assert out["view"]["ringing"] and out["view"]["state"] == "close_first"
