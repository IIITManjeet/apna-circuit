"""What would my own limit have kept? Every number must match the rule engine, also when stopping would have cost money."""
import json
from pathlib import Path

import pytest

from apna_circuit import limit, told, web

SAMPLE = (Path(__file__).parents[1] / "sample_trades.csv").read_text(encoding="utf-8")
HEAD = "symbol,trade_type,quantity,price,order_execution_time\n"


def test_the_sample_shows_what_came_after_the_limit():
    two = limit.from_file(SAMPLE)["by"][2]
    assert (two["all"], two["after"], two["broken"], two["of"]) == (-12450, -8400, 4, 6)
    assert sum(d["after"] for d in two["days"]) == two["after"] and any(d["after"] > 0 for d in two["days"])      # a win after the limit is not hidden


@pytest.mark.parametrize("amounts,n,after,late", [("-600,900,-1200,-2500,400", 2, -2100, 2), ("-600,900,-1200", 2, 0, 0), ("-100,-200,5000", 2, 5000, 1), ("500,900", 1, 0, 0), ("-5,-5,-5", 1, -10, 2), ("-600,0,-700,-1", 2, -1, 1)])
def test_one_day_from_amounts(amounts, n, after, late):
    d = limit.from_amounts(amounts)["by"][n]
    assert (d["after"], d["late"]) == (after, late) and d["all"] == sum(map(int, amounts.split(",")))


@pytest.mark.parametrize("bad", ["", "abc", "1.5", "--5", "99999999", ",".join(["1"] * 41), "1e5"])
def test_bad_amounts_are_refused(bad):
    with pytest.raises(ValueError):
        limit.from_amounts(bad)


def test_signed_numbers_need_no_ai():
    assert limit.signed("-600 +900 -1,200") == [-600, 900, -1200] and limit.signed("- ₹600, + ₹1,20,000") == [-600, 120000]
    assert not limit.signed("-600, 900") and not limit.signed("600 gaya") and not limit.signed("-600 phir +900")


@pytest.mark.parametrize("text", ["hello", HEAD, HEAD + "A,buy,x,1,2026-12-14T09:25:00\n", "a,b\n1,2\n", HEAD + "A,buy,1,10,2026-12-14T09:25:00\n", HEAD + "A,buy,1,10,2026-12-14T09:25:00\nA,sell,1,12,2026-12-15T09:25:00\n", "x" * 900_001])
def test_a_file_that_cannot_be_used_gets_a_plain_answer(text, capsys):
    with pytest.raises(ValueError) as e:
        limit.from_file(text)
    assert "file" in str(e.value) and "2026" not in str(e.value) + capsys.readouterr().out


def test_what_was_left_out_is_said():
    extra = "OPEN,buy,1,10,2026-12-21T09:25:00\nNIGHT,buy,1,10,2026-12-21T09:25:00\nNIGHT,sell,1,12,2026-12-22T09:25:00\nDAY,buy,1,10,2026-12-21T09:25:00\nDAY,sell,1,9,2026-12-21T09:35:00\n"
    d = limit.from_file(HEAD + extra)
    assert d["left_out"] == 2 and d["trades"] == 1


def test_the_page_answers_without_ai_and_keeps_nothing(monkeypatch):
    monkeypatch.setenv("LIVE", "off")
    ask = lambda **r: web.run({"do": "/api/limit", **r}, "someone")
    assert ask(text="-600 +900 -1200 -2500")["result"]["by"][2]["after"] == -2500 and ask(amounts="-1,-2,-3")["result"]["amounts"] == [-1, -2, -3]
    out = ask(csv=SAMPLE)
    assert out["result"]["by"][2]["after"] == -8400 and "NIFTY" not in json.dumps(out) and "state" not in out
    with pytest.raises(ValueError):
        ask(text="chhe sau gaya phir nau sau aaya")
    assert ask(text="main mar jaunga")["result"]["care"]


def test_yesterdays_trades_are_asked_for_in_order_only_here():
    assert "past days" in told.PROMPT and "past days" not in told.ANY_DAY and "in the order they happened" in told.ANY_DAY and "today or in the past" in told.ANY_DAY


def test_the_built_page_holds_the_engines_own_sample():
    import html, re
    day = [t for t in limit.build_trades(limit.read_tradebook(limit.io.StringIO(SAMPLE))).trades if str(t.closed.date()) == "2026-12-21"]
    one = limit.from_amounts(",".join(str(int(t.pnl)) for t in sorted(day, key=lambda t: t.closed)))
    for page, want in (("home", one), ("limit", limit.from_file(SAMPLE))):
        text = (Path(__file__).parents[1] / "apna_circuit" / f"{page}.html").read_text(encoding="utf-8")
        got = json.loads(html.unescape(re.search(r'data-sample="([^"]+)"', text)[1]))
        assert got == json.loads(json.dumps(want))


def test_one_loss_word_can_cover_several_amounts():
    for prompt in (told.PROMPT, told.ANY_DAY):
        assert "do baar loss 1100 aur 1700" in prompt


def test_a_written_amount_that_goes_missing_gets_a_second_look(monkeypatch):
    line = "500, 700 aur 900 ka nuksaan, phir 400 ka fayda"
    item = lambda *a: json.dumps({"trades": [{"outcome": "loss" if x < 0 else "profit", "rupees": abs(x)} for x in a], "gist": ""})
    answers = [item(400), item(-500, -700, -900, 400)]
    monkeypatch.setattr(told, "_ask", lambda *a, **k: answers.pop(0))
    assert told.find(line)[0] == [-500, -700, -900, 400] and not answers
    answers[:] = [item(400), item(400)]
    assert told.find(line)[0] == [400]                                   # still the person's to correct: never a third call
    answers[:] = [item(400), "not json"]
    assert told.find(line)[0] == [400]                                   # a failed second look does not lose the first


def test_prices_and_totals_do_not_cost_a_second_look():
    assert told.dropped([-500], "24500 CE mein 500 ka loss") == []
    assert told.dropped([-450, -450], "do trade, kul 900 ka loss") == []
    assert told.dropped([-500, 800], "500 loss aur 800 profit") == []


@pytest.mark.parametrize("line, first, second", [
    ("My capital is 50000. 500 lost, then 900 profit", [-500, 900], [50000, -500, 900]),
    ("paanch sau gaya, phir 900 ka fayda, phir 700 gaya", [-500, 900], [900, -700]),
    ("500 gaya, 900 gaya, 700 aaya", [-500, 700], [500, 900, 700]),
])
def test_a_wrong_second_look_never_replaces_a_right_first_one(monkeypatch, line, first, second):
    item = lambda a: json.dumps({"trades": [{"outcome": "loss" if x < 0 else "profit", "rupees": abs(x)} for x in a], "gist": ""})
    answers = [item(first), item(second)]
    monkeypatch.setattr(told, "_ask", lambda *a, **k: answers.pop(0))
    assert told.find(line)[0] == first


@pytest.mark.parametrize("text, amounts", [("500rs lost", [500]), ("1500rupees gaya", [1500]), ("500ka loss", [500]), ("24500CE mein 500 gaya", [500]), ("1st trade 700", [700]), ("1.5k gaya", [1500]), ("9" * 330, [])])
def test_amounts_written_close_to_a_word(text, amounts):
    assert told.given(text) == amounts


def test_too_many_trades_are_not_cut_in_silence():
    with pytest.raises(ValueError, match="40"):
        limit.from_words("-100 " * 52, False, None)


def test_adding_to_an_open_trade_after_the_limit_is_said():
    row = "{},{},{},{},2026-12-01T09:{}:00\n".format
    file = HEAD + row("A", "buy", 10, 100, "05") + row("B", "buy", 10, 100, "06") + row("A", "sell", 10, 90, "10") + row("B", "buy", 10, 80, "20") + row("B", "sell", 20, 85, "30")
    one = limit.from_file(file)["by"][1]
    assert one["late"] == 0 and one["adds"] == 1


def test_a_broken_reply_is_asked_for_once_more(monkeypatch):
    answers = ['{"trades": [', json.dumps({"trades": [{"outcome": "loss", "rupees": 600}], "gist": ""})]
    monkeypatch.setattr(told, "_ask", lambda *a, **k: answers.pop(0))
    assert told.find("600 gaya")[0] == [-600]
