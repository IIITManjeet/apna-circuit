"""A real trading day: they trade at their own broker and enter each result here. The counting and the lock are the usual ones."""
import pytest

from apna_circuit import web


@pytest.fixture
def day(monkeypatch):
    monkeypatch.delenv("SARVAM_API_KEY", raising=False)
    box = {"state": None}
    def go(do, real=True, **q):
        r = web.run({"do": do, "real": real, "state": box["state"], "text": "Agar do loss hue, kyunki ghar ka paisa hai", "q": q}, "1.1.1.1")
        box["state"] = r["state"]
        return r
    return go


def start(go, **q):
    go("/api/promise", plain="1", why="ghar ka paisa hai", **{"losses": "2", **q})
    return go("/api/confirm")["view"]


def test_two_real_losses_ring_and_close_the_day(day):
    v = start(day)
    assert v["real"] and v["state"] == "watching" and v["trades"] == [] and v["orders"] == []
    assert day("/api/trade", result="-1500")["view"]["hisaab"] == {**v["hisaab"], "trades": 1, "losses": 1, "result": -1500.0}
    assert day("/api/trade", result="4000")["view"]["state"] == "watching"
    v = day("/api/trade", result="-700")["view"]
    assert v["state"] == "locked" and v["ringing"] and v["hisaab"]["result"] == 1800 and [t["result"] for t in v["trades"]] == [-700, 4000, -1500]
    assert "band hai" in day("/api/trade", result="-1")["refused"] and "nahi hat" in day("/api/undo")["refused"]
    assert day("/api/pick")["result"]["reason"] == "ghar ka paisa hai"
    with pytest.raises(ValueError):
        day("/api/new")                                      # a real promise is not started again the same day


def test_a_wrong_entry_can_be_removed_before_the_limit(day):
    start(day); day("/api/trade", result="-1500")
    v = day("/api/undo")["view"]
    assert v["trades"] == [] and v["hisaab"]["losses"] == 0
    assert "nahi hat" in day("/api/undo")["refused"]
    day("/api/trade", result="-10"); assert day("/api/trade", result="-10")["view"]["state"] == "locked"


@pytest.mark.parametrize("bad", ["", "0", "-0", "12.5", "abc", "99999999", "1e5", "--5", " 5"])
def test_strange_amounts_are_explained(day, bad):
    start(day)
    with pytest.raises(ValueError, match="poore rupaye"):
        day("/api/trade", result=bad)


def test_a_rupee_limit_counts_profit_too(day, monkeypatch):
    from apna_circuit.engine import Rules
    v = web.Visit(None, "1.1.1.1", True); v.pending = (Rules(max_daily_loss=2000), "vaada", "", None); v.confirm()
    v.result("-1500"); v.result("1000"); assert v.view()["state"] == "watching"
    v.result("-1500"); assert v.view()["state"] == "locked"                    # exactly 2000 down


def test_it_works_at_night_and_shows_the_real_time(day, monkeypatch):
    from datetime import datetime
    class Late(datetime):
        @classmethod
        def now(cls, tz=None): return cls.combine(web.date.today(), web.time(21, 40))
    monkeypatch.setattr(web, "datetime", Late)
    assert start(day)["state"] == "watching"
    day("/api/trade", result="-5"); v = day("/api/trade", result="-5")["view"]
    assert v["state"] == "locked" and v["hisaab"]["limit_at"] == "21:40"


def test_the_two_kinds_of_day_do_not_mix(day):
    start(day)
    for do in ("/api/order", "/api/drop"):
        with pytest.raises(ValueError):
            day(do, symbol="NIFTY CE", side="buy")
    v = web.Visit(None, "1.1.1.1")
    assert not v.real and not v.do("/api/trade", {"result": "-5"}) and not v.do("/api/undo", {})
    assert day("/api/state", real=False)["view"]["real"]                           # a sealed real day stays real
