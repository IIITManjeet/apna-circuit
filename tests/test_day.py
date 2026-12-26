import threading
import time as clock
from datetime import date, datetime, time, timedelta
from decimal import Decimal

import pytest

from apna_circuit.day import Day, Log, PracticeBroker, Refused
from apna_circuit.engine import Fill, Rules

D = date(2026, 12, 28)


def at(s, day=D):
    return datetime.combine(day, time.fromisoformat(s))


def lose(b, start, end, sym="A", amount=10):
    b.place(sym, "buy", 1, 100, at(start))
    b.place(sym, "sell", 1, 100 - amount, at(end))


@pytest.fixture
def b():
    return PracticeBroker()


@pytest.fixture
def day(b):
    x = Day(D, Log(), b)
    x.promise(Rules(max_losses=2), at("09:00"))
    return x


def test_locks_after_second_loss_and_refuses_new_orders(day, b):
    lose(b, "09:30", "09:40")
    assert day.tick(at("09:40")) == "watching"
    lose(b, "09:50", "10:20")
    assert day.tick(at("10:20")) == "locked"
    with pytest.raises(Refused):
        b.place("A", "buy", 1, 100, at("10:21"))
    b.place("A", "buy", 1, 100, at("09:20", D + timedelta(1)))  # next day is open again


def test_open_position_must_be_closed_by_the_trader_first(day, b):
    b.place("OPEN", "buy", 1, 50, at("09:20"))
    lose(b, "09:30", "09:40"); lose(b, "09:50", "10:20")
    assert day.tick(at("10:20")) == "close_first"
    assert b.open_positions() == {"OPEN": 1}  # we never sold it
    b.place("OPEN", "sell", 1, 55, at("10:25"))
    assert day.tick(at("10:25")) == "locked"


def test_failed_or_slow_call_never_delays_the_lock(b):
    gate = threading.Event()
    for ring in (lambda h: 1 / 0, lambda h: gate.wait(5)):
        broker = PracticeBroker(); x = Day(D, Log(), broker, ring)
        x.promise(Rules(max_losses=1), at("09:00")); lose(broker, "09:30", "09:40")
        t = clock.time()
        assert x.tick(at("09:40")) == "locked" and clock.time() - t < 1
    gate.set()


def test_call_rings_once_with_the_promise(b):
    calls = []; x = Day(D, Log(), b, calls.append)
    x.promise(Rules(max_losses=1), at("09:00"), said="ek loss", recording="a.webm")
    b.place("OPEN", "buy", 1, 50, at("09:20")); lose(b, "09:30", "09:40")
    for _ in range(5):
        x.tick(at("09:41"))
    clock.sleep(.1)
    assert len(calls) == 1 and calls[0]["said"] == "ek loss" and calls[0]["at"] == "09:40"


def test_promise_only_gets_tighter_after_open(day):
    with pytest.raises(Refused):
        day.promise(Rules(max_losses=3), at("09:30"))
    with pytest.raises(Refused):
        day.promise(Rules(max_trades=5), at("09:30"))  # drops the old limit
    day.promise(Rules(max_losses=1, max_trades=5), at("09:30"))
    assert day.rules.max_losses == 1


def test_promise_can_change_before_open(day):
    day.promise(Rules(max_losses=4), at("09:10"))
    assert day.rules.max_losses == 4


def test_no_promise_change_after_limit(day, b):
    b.place("OPEN", "buy", 1, 50, at("09:20"))
    lose(b, "09:30", "09:40"); lose(b, "09:50", "10:20"); day.tick(at("10:20"))
    with pytest.raises(Refused):
        day.promise(Rules(max_losses=1), at("10:21"))


def test_same_broker_message_counts_once(day, b):
    lose(b, "09:30", "09:40")
    for _ in range(4):
        assert day.tick(at("09:41")) == "watching"
    assert day.hisaab()["trades"] == 1


def test_broker_trouble_shows_not_watching_then_recovers(day, b):
    real, b.fills = b.fills, lambda d: 1 / 0
    assert day.tick(at("09:30")) == "not_watching"
    b.fills = real
    lose(b, "09:30", "09:40"); lose(b, "09:41", "09:50")
    assert day.tick(at("09:55")) == "locked"  # catches up on what it missed
    assert day.hisaab()["missed_watching"]


def test_failed_lock_is_not_called_locked_and_is_retried(day, b):
    real, b.lock = b.lock, lambda d: 1 / 0
    lose(b, "09:30", "09:40"); lose(b, "09:50", "10:20")
    assert day.tick(at("10:20")) == "locking"
    b.lock = real
    assert day.tick(at("10:21")) == "locked"


def test_failed_lock_after_closing_says_locking(day, b):
    b.place("OPEN", "buy", 1, 50, at("09:20"))
    lose(b, "09:30", "09:40"); lose(b, "09:50", "10:20"); day.tick(at("10:20"))
    b.lock = lambda d: 1 / 0
    b.place("OPEN", "sell", 1, 50, at("10:25"))
    assert day.tick(at("10:25")) == "locking"


def test_restart_keeps_everything(tmp_path):
    log, orders = tmp_path / "log.db", tmp_path / "orders.db"
    x = Day(D, Log(log), PracticeBroker(orders)); x.promise(Rules(max_losses=1), at("09:00"))
    lose(x.broker, "09:30", "09:40"); x.tick(at("09:40"))
    y = Day(D, Log(log), PracticeBroker(orders))
    assert y.state(at("09:45")) == "locked"
    with pytest.raises(Refused):
        y.broker.place("A", "buy", 1, 1, at("09:46"))


def test_stop_time_works_without_any_trade(b):
    x = Day(D, Log(), b); x.promise(Rules(stop_time=time(11, 30)), at("09:00"))
    assert x.tick(at("11:29")) == "watching"
    assert x.tick(at("11:30")) == "locked"


@pytest.mark.parametrize("rules", [Rules(max_daily_loss=Decimal(20)), Rules(max_trades=2)])
def test_rupee_and_count_limits(b, rules):
    x = Day(D, Log(), b); x.promise(rules, at("09:00"))
    lose(b, "09:30", "09:40"); assert x.tick(at("09:40")) == "watching"
    lose(b, "09:50", "10:00"); assert x.tick(at("10:00")) == "locked"


def test_selling_yesterdays_position_counts_its_loss_but_not_as_a_new_trade(b):
    b.place("OLD", "buy", 1, 100, at("14:00", D - timedelta(3)))
    x = Day(D, Log(), b); x.promise(Rules(max_losses=1), at("09:00"))
    b.place("OLD", "sell", 1, 50, at("09:30"))
    assert x.tick(at("09:30")) == "locked"  # the loss was booked today, so it counts
    assert x.hisaab()["trades"] == 0 and x.hisaab()["result"] == -50


def test_real_broker_without_close_only_rings_again_and_shows_late_trades(b):
    b.close_only = lambda d: None; calls = []
    day = Day(D, Log(), b, calls.append); day.promise(Rules(max_losses=2), at("09:00"))
    b.place("OPEN", "buy", 1, 50, at("09:20"))
    lose(b, "09:30", "09:40"); lose(b, "09:50", "10:20"); day.tick(at("10:20"))
    lose(b, "10:22", "10:30", "LATE", 40); b.place("OPEN", "sell", 1, 50, at("10:31"))
    assert day.tick(at("10:31")) == "locked"
    h = day.hisaab()
    assert (h["late_trades"], h["late_result"], h["limit_at"]) == (1, -40, "10:20")
    clock.sleep(.1)
    assert [c["again"] for c in calls] == [False, True]


def test_there_is_no_unlock():
    assert not [n for n in (*dir(Day), *dir(PracticeBroker)) if "unlock" in n.lower() or "release" in n.lower()]


# ---- holes found by the reviewers

def test_losses_count_even_if_never_flat(day, b):
    b.place("A", "buy", 76, 100, at("09:20"))
    b.place("A", "sell", 75, 50, at("09:30")); b.place("A", "buy", 75, 100, at("09:31"))
    assert day.tick(at("09:31")) == "watching"
    b.place("A", "sell", 75, 50, at("09:40"))
    assert day.tick(at("09:40")) == "close_first"
    assert day.hisaab()["losses"] == 2 and day.hisaab()["result"] < -7000


def test_part_fills_of_one_exit_are_one_loss(day, b):
    b.place("A", "buy", 75, 100, at("09:20"))
    for q in (25, 25, 25):
        b.place("A", "sell", q, 90, at("09:30"))
    assert day.tick(at("09:30")) == "watching" and day.hisaab()["losses"] == 1


def test_after_the_limit_only_closing_is_possible(day, b):
    b.place("OPEN", "buy", 1, 50, at("09:20"))
    lose(b, "09:30", "09:40"); lose(b, "09:50", "10:20"); day.tick(at("10:20"))
    for sym in ("OPEN", "NEW"):
        with pytest.raises(Refused):
            b.place(sym, "buy", 1, 50, at("10:21"))
    b.place("OPEN", "sell", 1, 50, at("10:22"))
    assert day.tick(at("10:22")) == "locked"


@pytest.mark.parametrize("bad", [dict(max_losses=1.0), dict(max_trades="2"), dict(max_losses=True),
                                 dict(max_daily_loss=500.5), dict(max_daily_loss=Decimal("NaN")), dict(stop_time="11:30")])
def test_wrong_types_are_refused_at_once(bad):
    with pytest.raises(ValueError):
        Rules(**bad)


@pytest.mark.parametrize("t", [time(1, 30), time(9, 15), time(15, 30), time(23, 0)])
def test_stop_time_outside_market_hours_is_refused(b, t):
    with pytest.raises(Refused):
        Day(D, Log(), b).promise(Rules(stop_time=t), at("09:00"))


def test_silence_is_not_watching(day):
    assert day.state(at("09:20")) == "not_watching"      # never heard from the broker
    day.tick(at("09:20"))
    assert day.state(at("09:20:10")) == "watching"
    assert day.state(at("09:20:16")) == "not_watching"


def test_stop_time_needs_no_broker(b):
    calls = []; x = Day(D, Log(), b, calls.append); x.promise(Rules(stop_time=time(11, 30)), at("09:00"))
    real, b.fills = b.fills, lambda d: 1 / 0
    assert x.tick(at("11:31")) == "locking"
    clock.sleep(.1); assert len(calls) == 1
    b.fills = real
    assert x.tick(at("11:32")) == "locked"


def test_missing_fill_waits_instead_of_guessing(day, b):
    lose(b, "09:30", "09:40", amount=-10); lose(b, "09:41", "09:50", amount=-10)
    real = b.fills
    b.fills = lambda d: real(d)[1:]                      # the first buy has not arrived
    assert day.tick(at("09:50")) == "not_watching"
    b.fills = real
    assert day.tick(at("09:51")) == "watching"


def test_order_of_the_brokers_list_does_not_matter(day, b):
    lose(b, "09:30", "09:30"); lose(b, "09:31", "09:31")
    real = b.fills; b.fills = lambda d: real(d)[::-1]
    assert day.tick(at("09:31")) == "locked"


def test_odd_broker_formats(day, b):
    from datetime import timezone
    ist = timezone(timedelta(hours=5, minutes=30))
    bad = Fill("A", "BUY", 1, None, at("09:30"))
    b.fills, b.open_positions = lambda d: [("1", bad)], lambda: {"A": 1}
    assert day.tick(at("09:30")) == "not_watching"
    good = [("1", Fill("A", "BUY", 1, 100, at("09:30").replace(tzinfo=ist))), ("2", Fill("A", " Sell", 1, 90, at("09:31").replace(tzinfo=ist)))]
    b.fills, b.open_positions = lambda d: good, lambda: {}
    assert day.tick(at("09:31")) == "watching" and day.hisaab()["losses"] == 1


def test_lost_lock_is_noticed_and_put_back(day, b):
    lose(b, "09:30", "09:40"); lose(b, "09:50", "10:20"); assert day.tick(at("10:20")) == "locked"
    real, b.lock = b.lock, lambda d: 1 / 0
    b.db.execute("delete from locks"); b.db.commit()
    assert day.tick(at("10:21")) == "locking"
    b.lock = real
    assert day.tick(at("10:22")) == "locked"


def test_third_trade_breaks_a_two_trade_limit_even_if_all_are_open(b):
    x = Day(D, Log(), b); x.promise(Rules(max_trades=2), at("09:00"))
    for i, s in enumerate("ABC"):
        b.place(s, "buy", 1, 100, at(f"09:3{i}"))
        assert x.tick(at(f"09:3{i}")) == ("watching" if i < 2 else "close_first")


def test_sold_options_do_not_cause_a_false_lock(b):
    f = [(str(i), Fill(s, side, 75, p, at(t))) for i, (s, side, p, t) in enumerate(
        (("a", "sell", 100, "09:30"), ("b", "sell", 100, "09:30"), ("c", "buy", 20, "09:30"), ("d", "buy", 20, "09:30"),
         ("a", "buy", 40, "10:30"), ("b", "buy", 40, "10:30"), ("c", "sell", 5, "10:30"), ("d", "sell", 5, "10:30")))]
    b.fills = lambda d: f
    x = Day(D, Log(), b); x.promise(Rules(max_losses=2), at("09:00"))
    assert x.tick(at("10:30")) == "watching" and x.hisaab()["sold_first"]
    with pytest.raises(Refused):
        b.place("Z", "sell", 1, 10, at("10:31"))          # practice broker: buyers only


def test_crash_before_the_call_still_rings_after_restart(b):
    log = Log(); x = Day(D, log, b); x.promise(Rules(max_losses=1), at("09:00")); lose(b, "09:30", "09:40"); x.tick(at("09:40"))
    log.db.execute("delete from events where kind='call'"); log.db.commit()
    calls = []; y = Day(D, log, b, calls.append); y.tick(at("09:41")); clock.sleep(.1)
    assert len(calls) == 1


def test_weekend_on_a_real_broker(b):
    b.practice = False; s = date(2026, 12, 27)
    x = Day(s, Log(), b); x.promise(Rules(stop_time=time(11, 30)), at("09:00", s))
    assert x.tick(at("11:31", s)) == "holiday"


def test_broken_log_never_looks_calm(day, b):
    day.tick(at("09:20")); import sqlite3
    def full(*a, **k): raise sqlite3.OperationalError("disk is full")
    day.log.add = full
    assert day.tick(at("09:21")) == "not_watching"
