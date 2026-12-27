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


@pytest.mark.parametrize("bad", ["", "-0", "1,,2", "1,", "12.5", "abc", "99999999", "1e5", "--5", " 5"])
def test_strange_amounts_are_explained(day, bad):
    start(day)
    with pytest.raises(ValueError, match="poore rupaye"):
        day("/api/trade", result=bad)


def test_a_rupee_limit_counts_profit_too(day, monkeypatch):
    from apna_circuit.engine import Rules
    v = web.Visit(None, "1.1.1.1", True); v.pending = (Rules(max_daily_loss=2000), "vaada", "", None); v.confirm()
    v.told("-1500"); v.told("1000"); assert v.view()["state"] == "watching"
    v.told("-1500"); assert v.view()["state"] == "locked"                    # exactly 2000 down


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


# ---- told in one breath
from apna_circuit import sarvam, talk, told


def reply(monkeypatch, trades, signs=None, gist="", english=None):
    """Stand-ins for Sarvam: what 105B and Prism would say."""
    asked = []
    def ask(system, user, name, schema):
        asked.append(user); return __import__("json").dumps({"trades": [{"outcome": o, "rupees": r} for o, r in (trades if "(The same" not in user else english or [])], "gist": gist})
    monkeypatch.setattr(told, "_ask", ask)
    monkeypatch.setattr(told, "judge", lambda text, q: {k: {"noul": (signs or {}).get(k, 0.02)} for k in q})
    monkeypatch.setattr(told, "in_english", lambda text, lang: "in english" if english is not None else "")
    monkeypatch.setattr(told.notes, "vector", lambda text: "VEC")
    return asked


def run(job, *args):
    from apna_circuit.app import with_key
    return with_key(job, *args)


def test_one_breath_gives_the_trade_and_the_warning(monkeypatch):
    reply(monkeypatch, [("loss", 500)], {"recover": 0.97}, "wants to win it back")
    assert told.take("CE mein 500 gaya, ab recover karta hoon", True, run) == {"text": "CE mein 500 gaya, ab recover karta hoon", "trades": [-500], "missing": 0, "sign": "recover", "care": False, "vector": "VEC"}


def test_a_number_they_never_said_is_not_believed(monkeypatch):
    reply(monkeypatch, [("profit", 500)])
    out = told.take("Bank Nifty 48200 pe becha, 950 ka fayda", True, run)
    assert out["trades"] == [] and out["missing"] == 1
    assert told.said(12000, "12k gaya") and told.said(1000, "twice, 500 each") and told.said(1500, "dedh hazaar") and told.said(1800, "Lost 1,800") and not told.said(48200, "950 ka fayda")


def test_a_second_look_only_when_nothing_was_found(monkeypatch):
    asked = reply(monkeypatch, [], english=[("loss", 400)])
    assert told.take("ચારસો રૂપિયા ગયા", True, run)["trades"] == [-400] and len(asked) == 2
    asked = reply(monkeypatch, [], english=[("loss", 400)])
    assert told.take("Position abhi khuli hai, 400 minus", True, run)["trades"] == [] and len(asked) == 1


def test_words_of_despair_bring_help_and_nothing_else(monkeypatch):
    reply(monkeypatch, [("loss", 500)], {"danger": 0.9, "recover": 0.9})
    out = told.take("ab kuch nahi bacha", True, run)
    assert out["care"] and out["sign"] is None and out["vector"] is None


@pytest.mark.parametrize("bad", ["", "not json", '{"trades": [{"outcome": "loss"}]}', '{"trades": [{"outcome": "loss", "rupees": true}], "gist": ""}', '{"trades": [{"outcome": "loss", "rupees": 99999999999}], "gist": ""}'])
def test_a_strange_reply_never_becomes_a_trade(monkeypatch, bad):
    monkeypatch.setattr(told, "_ask", lambda *a: bad); monkeypatch.setattr(told, "judge", lambda *a: {}); monkeypatch.setattr(told, "in_english", lambda *a: "")
    assert told.take("bahut bura din", True, run)["trades"] == []


def test_without_sarvam_plain_words_still_work():
    assert told.guess("500 ka loss")[0] == [-500] and told.guess("1,200 ka fayda")[0] == [1200] and told.guess("24500 CE liya, 300 loss")[0] == []


def test_the_pause_only_suggests_and_stopping_is_their_choice(day):
    start(day); assert day("/api/say", )["view"]["state"] == "watching"                      # telling changes nothing by itself
    out = day("/api/pause", sign="recover")
    assert "ghar ka paisa hai" in out["result"]["text"] and out["view"]["state"] == "watching"
    for bad in ("", "other", "mood"):
        with pytest.raises(ValueError):
            day("/api/pause", sign=bad)
    v = day("/api/stop")["view"]
    assert v["state"] == "locked" and not v["ringing"] and v["hisaab"]["why"] == "stopped by choice" and "refused" in day("/api/stop")


def test_practice_days_do_not_have_these():
    for do in ("/api/say", "/api/pause", "/api/stop"):
        with pytest.raises(ValueError):
            web.run({"do": do, "text": "500 loss", "q": {"sign": "recover"}}, "1.1.1.1")
