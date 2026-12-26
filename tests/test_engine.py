from datetime import date, datetime, time
from decimal import Decimal as D

import pytest

from apna_circuit import sarvam
from apna_circuit.talk import STOP, is_distress
from apna_circuit.engine import Fill, Rules, build_trades, read_tradebook, replay
from apna_circuit.sarvam import SarvamError, rules_from_json


def f(side, qty, price, hhmm, symbol="X", day=21):
    h, m = map(int, hhmm.split(":"))
    return Fill(symbol, side, D(qty), D(price), datetime(2026, 12, day, h, m))


def trip(pnl, start, end, symbol="X", day=21):
    return [f("buy", 1, 1000, start, symbol, day), f("sell", 1, 1000 + pnl, end, symbol, day)]


def one_day(fills, rules):
    return replay(build_trades(sorted(fills, key=lambda x: x.at)), rules)[0]


def test_partial_fills_are_one_trade():
    b = build_trades([f("buy", 50, 100, "9:20"), f("buy", 50, 102, "9:21"),
                      f("sell", 30, 99, "9:30"), f("sell", 70, 99, "9:31")])
    assert [t.pnl for t in b.trades] == [D(-200)]


def test_short_and_flip():
    b = build_trades([f("sell", 10, 100, "9:20"), f("buy", 20, 90, "9:30"), f("sell", 10, 95, "9:40")])
    assert [t.pnl for t in b.trades] == [D(100), D(50)]


def test_two_losses_stop():
    d = one_day(trip(-100, "9:20", "9:30") + trip(-50, "9:40", "9:50") + trip(-500, "10:00", "10:10"),
                Rules(max_losses=2))
    assert d.stopped_at.time() == time(9, 50)
    assert (d.actual, d.after_stop_pnl) == (D(-650), D(-500))


def test_late_trades_can_win():
    d = one_day(trip(-100, "9:20", "9:30") + trip(700, "9:40", "9:50"), Rules(max_losses=1))
    assert d.after_stop_pnl == 700


def test_trade_already_open_at_stop_is_kept():
    d = one_day(trip(-100, "9:20", "9:40") + trip(-70, "9:30", "10:30", "Y"), Rules(max_losses=1))
    assert d.after_stop == []


def test_flip_at_the_stop_moment_counts_as_new_trade():
    d = one_day([f("buy", 1, 100, "9:20"), f("sell", 2, 90, "9:30"), f("buy", 1, 95, "9:40")],
                Rules(max_losses=1))
    assert [t.pnl for t in d.after_stop] == [D(-5)]


def test_daily_loss_and_trade_count():
    fills = trip(-1000, "9:20", "9:30") + trip(-2000, "9:40", "9:50") + trip(50, "10:00", "10:05")
    assert one_day(fills, Rules(max_daily_loss=D(3000))).after_stop_pnl == 50
    assert one_day(fills, Rules(max_trades=1)).after_stop_pnl == -1950


def test_stop_time_wins_when_earlier():
    fills = trip(10, "9:20", "9:30") + trip(-20, "11:05", "11:10") + trip(-20, "11:20", "11:30")
    d = one_day(fills, Rules(max_losses=2, stop_time=time(11)))
    assert d.stopped_at.time() == time(11) and len(d.after_stop) == 2


def test_overnight_and_open_positions_left_out():
    b = build_trades([f("buy", 1, 100, "15:00"), f("sell", 1, 90, "9:20", day=22),
                      f("buy", 1, 5, "10:00", "OPT", 22)])
    assert not b.trades and len(b.overnight) == 1 and b.still_open == ["OPT"]


def test_days_are_separate():
    fills = trip(-1, "9:20", "9:30", day=21) + trip(-1, "9:20", "9:30", day=22)
    assert all(d.stopped_at is None for d in replay(build_trades(fills), Rules(max_losses=2)))


def test_model_answer_is_checked():
    r = rules_from_json('{"max_losses":2,"max_daily_loss":3000,"max_trades":null,"stop_time":"14:30"}')
    assert r == Rules(2, D(3000), None, time(14, 30))
    for bad in ('{}', '[]', 'sorry', '{"max_losses":2.5}', '{"max_losses":-1}', '{"stop_time":"kal"}'):
        with pytest.raises(SarvamError):
            rules_from_json(bad)


def test_averaging_down_after_the_stop_breaks_the_rule():
    d = one_day(trip(-100, "9:20", "9:40") + [f("buy", 1, 100, "9:30", "Y"),
                f("buy", 3, 90, "10:00", "Y"), f("sell", 4, 80, "10:30", "Y")], Rules(max_losses=1))
    assert d.after_stop == [] and d.added_after == 1 and d.broken


def test_add_on_after_stop_time_counts():
    d = one_day([f("buy", 1, 100, "10:00"), f("buy", 1, 99, "11:07"), f("sell", 2, 98, "11:30")],
                Rules(stop_time=time(11)))
    assert d.added_after == 1 and d.broken


@pytest.mark.parametrize("said", [
    "ab jeena nahi hai", "मर जाऊंगा", "khudkushi", "खुदकुशी", "सुसाइड", "फांसी", "kill myself",
    "zeher kha lunga", "mar jaana hai", "mar jana chahta hoon", "mai mar jaaunga", "जीने का मन नहीं",
    "jeene ka mann nahi", "jindagi khatam", "ज़िंदगी ख़त्म", "main barbaad ho gaya", "जान दे दूंगा"])
def test_distress_is_caught_without_ai(said):
    assert is_distress(said)


@pytest.mark.parametrize("said", ["market gir gaya, bas ek aur", "recover karna hai", "ek aur trade"])
def test_ordinary_excuses_are_not_distress(said):
    assert not is_distress(said)


def test_demo_stop_needs_a_clear_answer():
    for said in ("band karo", "haan band", "theek hai band kar do", "rukta hoon", "बंद करो"):
        assert STOP.fullmatch(said), said
    for said in ("stop nahi karunga", "stop loss laga diya hai, ek aur trade", "ruk jao ek aur",
                 "abhi band karne ka mood nahi", "bas ab nahi rukunga", "non-stop karunga"):
        assert not STOP.fullmatch(said), said


def test_broken_sarvam_replies_give_a_clear_error(monkeypatch):
    for bad in ({}, {"choices": []}, {"choices": [{"message": {"content": None}}]}):
        monkeypatch.setattr(sarvam, "_post", lambda *a, **k: bad)
        for call in (sarvam.understand, sarvam.sort_answer, sarvam.speak_b64):
            with pytest.raises(SarvamError):
                call("x")


def test_bad_csv_rows(tmp_path):
    head = "symbol,trade_type,quantity,price,order_execution_time\n"
    for row in ("X,buy", "X,buy,NaN,1,2026-12-21T10:00:00", "X,buy,1,NaN,2026-12-21T10:00:00"):
        p = tmp_path / "t.csv"
        p.write_text(head + row)
        with pytest.raises(ValueError):
            read_tradebook(p)
