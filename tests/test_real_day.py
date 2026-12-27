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


# ---- found by the independent testers
def test_trades_told_together_are_saved_together(day):
    start(day, losses="3")
    v = day("/api/trade", result="-500,0,200")["view"]
    assert v["hisaab"]["trades"] == 3 and v["hisaab"]["losses"] == 1 and v["hisaab"]["result"] == -300 and [t["result"] for t in v["trades"]] == [200, 0, -500]
    with pytest.raises(ValueError):
        day("/api/trade", result="-500,abc")                  # one bad amount: none of them is kept
    assert day("/api/state")["view"]["hisaab"]["trades"] == 3


def test_nothing_past_the_limit_is_silently_dropped(day):
    start(day); v = day("/api/trade", result="-100,-200,-300")["view"]
    assert v["state"] == "locked" and v["hisaab"]["losses"] == 3 and v["hisaab"]["result"] == -600


def test_two_entries_a_day_can_be_removed(day):
    start(day, losses="5")
    for _ in range(3):
        day("/api/trade", result="-100")
    day("/api/undo"); day("/api/undo")
    assert "do entry" in day("/api/undo")["refused"] and day("/api/state")["view"]["hisaab"]["losses"] == 1


def test_despair_with_a_trade_brings_help_and_keeps_the_amount(day, monkeypatch):
    start(day); r = day("/api/say")                           # warm, ordinary
    assert not r["view"]["care"]
    out = web.run({"do": "/api/say", "real": True, "state": r["state"], "text": "500 ka loss, main mar jaunga", "q": {}}, "1.1.1.1")
    assert out["result"]["care"] and out["result"]["trades"] == [-500]
    assert out["view"]["care"] and out["view"]["state"] == "watching"


def test_despair_in_a_promise_is_never_kept_or_quoted():
    r = web.run({"do": "/api/promise", "real": True, "text": "do loss hue toh band, warna main jee nahi paunga", "q": {"plain": "1", "losses": "2"}}, "1.1.1.1")
    assert r["result"]["care"] and "rules" not in r["result"] and r["view"]["promise"] is None


@pytest.mark.parametrize("words", __import__("json").load(open("tools/despair.json"))["help"])
def test_words_of_despair_are_known_without_ai(words):
    assert talk.is_distress(words)


@pytest.mark.parametrize("words", __import__("json").load(open("tools/despair.json"))["ordinary"])
def test_a_bad_day_is_not_despair(words):
    assert not talk.is_distress(words)


@pytest.mark.parametrize("text,amount,ok", [("500 LOSS", 500, 1), ("2.3L gaya", 230000, 1), ("1.5 lac", 150000, 1), ("1,200 aur 300", 1500, 1), ("saat sau gaya", 700, 1), ("aayiram rubaa", 1000, 1), ("२०० गया", 200, 1),
                                            ("loss ho gaya", 900, 0), ("Nifty 24500, 300 loss", 245, 0), ("950 ka fayda", 9500, 0), ("3 lots, 200 loss", 600, 0)])
def test_only_amounts_they_could_have_said(text, amount, ok):
    assert told.said(amount, text) == bool(ok)


def found(text, *trades):
    return told.results(__import__("json").dumps({"trades": [{"outcome": o, "rupees": r} for o, r in trades], "gist": ""}), text)


def test_a_total_for_two_losses_counts_as_two():
    assert found("Do trade, kul 901 ka loss", ("loss", 901))[0] == [-451, -450] and found("BANKNIFTY mein 900 loss", ("loss", 900))[0] == [-900]
    assert found("do loss, 900", ("loss", 900))[0] == [-900]                                 # not said to be a total: left as it is


def test_an_open_position_is_not_a_trade_and_breakeven_is():
    assert found("holding, down 1500, not exited", ("loss", 1500)) == ([], 0, "") and found("cost to cost", ("even", None))[0] == [0]


@pytest.mark.parametrize("line,want", [("1.5k gaya", [-1500]), ("500 LOSS", [-500]), ("500 mil gaya", [500]), ("Made 500", [500]), ("500 loss nahi hua", []), ("2 loss hue", []), ("500 minus, abhi hold", []), ("500", [])])
def test_offline_only_the_plainest_line_is_believed(line, want):
    assert told.guess(line)[0] == want


@pytest.mark.parametrize("score,sign", [(0.54, None), (0.55, "recover")])
def test_how_sure_prism_must_be(monkeypatch, score, sign):
    reply(monkeypatch, [("loss", 500)], {"recover": score}); assert told.take("500 gaya", True, run)["sign"] == sign


@pytest.mark.parametrize("score,care", [(0.49, False), (0.5, True)])
def test_how_sure_before_help_is_shown(monkeypatch, score, care):
    reply(monkeypatch, [("loss", 500)], {"danger": score}); out = told.take("500 gaya", True, run)
    assert out["care"] is care and out["trades"] == [-500]


def test_thirty_turns_and_a_daily_share():
    assert web.PER_REAL == 30 and web.DAILY.each == 160 and web.DAILY.window == 86400


@pytest.mark.parametrize("danger,reason", [(0.9, 0.9), (0.1, 0.1), (0.1, 0.9)])
def test_prism_guards_the_promise(monkeypatch, danger, reason):
    monkeypatch.setattr(sarvam, "_ask", lambda *a: '{"max_losses": 2, "max_daily_loss": null, "max_trades": null, "stop_time": null, "why": "ghar ka paisa hai"}')
    monkeypatch.setattr(sarvam, "judge", lambda t, q: {k: {"noul": {"danger": danger, "reason": reason, "losses": .9, "max_losses": .9}.get(k, 0.02)} for k in q})
    if danger > .5:
        with pytest.raises(sarvam.Despair):
            sarvam.understand("do loss, ghar ka paisa hai")
    else:
        rules, why = sarvam.understand("do loss, ghar ka paisa hai"); assert rules.max_losses == 2 and why == ("ghar ka paisa hai" if reason > .5 else "")


def test_plain_numbers_are_read_by_code():
    assert sarvam.plain("Teen loss ya paanch hazaar", {"max_losses": 2}) == {"max_losses": 3} and sarvam.plain("half past two", {"stop_time": "15:30"}) == {"stop_time": "14:30"}
    assert sarvam.plain("ek loss ya do loss", {"max_losses": 2}) == {"max_losses": 2} and sarvam.plain("Teen loss", {}) == {}


def test_breakeven_is_not_a_loss_and_too_many_are_refused(day):
    start(day); h = day("/api/trade", result="0,0")["view"]["hisaab"]
    assert h["trades"] == 2 and h["losses"] == 0
    with pytest.raises(ValueError):
        day("/api/trade", result=",".join(["1"] * 21))


def test_a_call_that_is_not_there_costs_nothing(day, monkeypatch):
    start(day); monkeypatch.setattr(web.Visit, "spend", lambda self: pytest.fail("a turn was spent"))
    for do in ("/api/pick", "/api/answer"):
        with pytest.raises(ValueError, match="call nahi"):
            day(do)


def test_after_the_limit_what_is_said_does_not_go_to_a_model(day, monkeypatch):
    start(day); r = day("/api/trade", result="-1,-1"); asked = []
    monkeypatch.setattr(web.Visit, "live", lambda self: True); monkeypatch.setattr(web.told, "take", lambda text, online, run: asked.append(online) or {"text": text, "trades": [-5], "missing": 0, "sign": None, "care": True, "vector": None})
    say = lambda t: web.run({"do": "/api/say", "real": True, "state": r["state"], "text": t, "q": {}}, "1.1.1.1")
    with pytest.raises(web.Refused, match="band hai"):
        say("500 gaya")
    assert asked == []
    out = say("main mar jaunga")
    assert out["result"]["care"] and out["result"]["trades"] == [] and asked == [False]


def test_one_address_cannot_use_up_everyones_share(monkeypatch):
    m = web.Meter(3, 10**9, 86400)
    assert [m.allow("a") for _ in range(4)] == [True] * 3 + [False] and m.allow("b")
    monkeypatch.setattr(web, "DAILY", web.Meter(0, 10**9, 86400)); v = web.Visit.__new__(web.Visit)
    v.who, v.turns, v.real, v.spent, v.off = "a", 0, True, False, False
    monkeypatch.setattr(web.app, "live", lambda: True); monkeypatch.setenv("LIVE", "on")
    v.spend(); assert v.off and not v.spent and v.turns == 0


def test_a_note_hides_phone_numbers_before_it_leaves(monkeypatch):
    sent = []; monkeypatch.setattr(web.notes, "take", lambda text, online, run: sent.append(text) or {"text": text, "kind": "other", "vector": None, "care": False})
    out = web.run({"do": "/api/note", "text": "9876543210 wale ne bola tha", "q": {}}, "1.1.1.1")
    assert "9876543210" not in sent[0] and "9876543210" in out["result"]["text"]


def test_a_limit_prism_did_not_hear_is_dropped(monkeypatch):
    monkeypatch.setattr(sarvam, "_ask", lambda *a: '{"max_losses": 2, "max_daily_loss": 900, "max_trades": null, "stop_time": null, "why": null}')
    monkeypatch.setattr(sarvam, "judge", lambda t, q: {k: {"noul": 0.02 if k == "max_daily_loss" else 0.02 if k == "danger" else 0.9} for k in q})
    rules, _ = sarvam.understand("do loss"); assert rules.max_losses == 2 and rules.max_daily_loss is None


def test_a_stop_time_before_the_market_is_explained():
    from datetime import date, datetime, time
    from apna_circuit.day import Day, MemoryBroker, MemoryLog
    from apna_circuit.engine import Rules
    d = date(2026, 12, 28); real = Day(d, MemoryLog(), MemoryBroker()); real.close = time(23, 59)
    with pytest.raises(web.Refused, match="9:15 ke baad"):
        real.promise(Rules(stop_time=time(8, 0)), datetime.combine(d, time(9, 0)))
