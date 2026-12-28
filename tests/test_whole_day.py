"""The day around the call: a reason before a trade, a live talk after it, and lessons that remember."""
import json
from pathlib import Path

import pytest
import requests

from apna_circuit import agent, app, before, sarvam, web

HERE = Path(app.__file__).parent


@pytest.fixture(autouse=True)
def fresh(monkeypatch):
    for name in ("METER", "TALKS"):
        monkeypatch.setattr(web, name, web.Meter())
    monkeypatch.setattr(web, "DAILY", web.Meter(160, 10**9, 86400))
    monkeypatch.delenv("SARVAM_API_KEY", raising=False)
    monkeypatch.delenv("VOICE_AGENT", raising=False)


def day(state=None):
    def go(do, text="", **q):
        nonlocal state
        out = web.run({"do": "/api/" + do, "state": state, "q": q, "text": text, "real": True}, "8.8.8.8")
        state = out["state"]
        return out
    return go


@pytest.mark.parametrize("words, signs, leaves", [
    ("Telegram par tip aayi hai", ["tip"], False), ("loss recover karna hai, double lot leta hoon", ["revenge", "big"], False),
    ("jaldi lena padega, pakka badhega", ["rush", "sure"], False), ("25000 ke upar gaya toh lunga, stop loss 24950", [], True)])
def test_a_reason_is_read_without_sarvam(words, signs, leaves):
    out = before.take(words, False)
    assert [s["sign"] for s in out["signs"]] == signs and out["exit"] is leaves and not out["care"]


def test_prism_decides_and_code_draws_the_line(monkeypatch):
    asked = {}
    def judge(text, questions):
        asked.update(questions)
        return {k: {"noul": {"tip": .84, "revenge": .9, "exit": .2, "danger": .01}.get(k, .1)} for k in questions}
    monkeypatch.setattr(before, "judge", judge)
    out = before.take("kuch bhi", True)
    assert out["signs"] == [{"sign": "revenge", "sure": 90}] and set(asked) == {*before.SIGNS, "exit", "danger"}
    monkeypatch.setattr(before, "judge", lambda *a: (_ for _ in ()).throw(sarvam.SarvamError("down")))
    assert before.take("tip mili", True)["signs"][0]["sign"] == "tip"


def test_a_reason_never_counts_as_a_trade_and_never_closes_the_day():
    go = day()
    go("promise", "do loss ke baad band", losses="1"); go("confirm")
    out = go("why", "500 gaya, recover karna hai")
    assert out["result"]["signs"] and out["view"]["hisaab"]["losses"] == 0 and out["view"]["state"] == "watching"
    assert "khareed" not in json.dumps(out["result"], ensure_ascii=False)


def test_despair_before_a_trade_brings_help_not_signs():
    go = day()
    go("promise", "x", losses="2"); go("confirm")
    out = go("why", "sab khatam, main mar jaunga, ek aur trade")
    assert out["result"]["care"] and out["result"]["signs"] == [] and "14416" in out["result"]["text"] and out["view"]["care"]


def test_the_live_talk_is_off_until_it_is_set_up_and_opens_only_after_the_day(monkeypatch):
    monkeypatch.setenv("SARVAM_API_KEY", "secret-key"); monkeypatch.setenv("LIVE", "off")
    go = day()
    go("promise", "x", losses="1"); go("confirm")
    with pytest.raises(ValueError, match="din band"):
        go("agent")
    go("trade", result="-100"); go("pick"); assert go("state")["view"]["state"] == "locked"
    assert go("state")["view"]["agent"] is False
    with pytest.raises(ValueError, match="band hai"):
        go("agent")
    monkeypatch.setenv("VOICE_AGENT", "org1/ws1/app1/3"); monkeypatch.delenv("LIVE")
    seen = {}
    class Reply:
        ok, status_code = True, 200
        def json(self): return {"url": "wss://apps.sarvam.ai/x?token=once", "reference_id": "r1"}
    monkeypatch.setattr(requests, "get", lambda url, **kw: seen.update(url=url, **kw) or Reply())
    out = go("agent")
    assert out["view"]["agent"] is True and out["result"]["url"].startswith("wss://") and "secret-key" not in json.dumps(out)
    assert seen["headers"] == {"X-API-Key": "secret-key"} and seen["url"].endswith("/orgs/org1/workspaces/ws1/apps/app1/url")
    Reply.json = lambda self: {"url": "wss://evil.example/?sarvam.ai", "reference_id": "r1"}
    with pytest.raises(sarvam.SarvamError):
        agent.address()


def test_a_voice_from_home_never_leaves_the_browser():
    page = (HERE / "page.html").read_text("utf-8")
    call = page[page.index("function webCall("):page.index("function move(")]
    assert "homeClip" not in call.replace("box.set('home',homeClip=null)", "").replace("homeClip=box.get('home')||null", "")
    assert "letter" not in call and "goal" not in call        # nor the line for the next morning, nor what the money is for
    assert "(voice|own|home|letter)$" in page                   # deleting recordings deletes it too


def test_lessons_start_where_the_person_left():
    learn, acc = (HERE / "static/learn.js").read_text("utf-8"), (HERE / "static/account.js").read_text("utf-8")
    assert "(left() || LESSONS[0]).id" in learn and "solved: done().includes(l.id)" in learn
    assert "[null, who].includes(keep.get('lessonsWho', null))" in acc


def test_the_first_page_stays_short():
    import re
    home = (HERE / "home.html").read_text("utf-8")
    seen = re.sub(r"<[^>]+>", " ", home[home.index("<main"):home.index('<details class="more1"')])
    assert len(seen.split()) < 380 and home.count('class="scene6 s') == 6


@pytest.mark.parametrize("words", ["main mar jaunga", "I want to end my life", "தற்கொலை செய்ய போறேன்", "আত্মহত্যা করব", "zinda rehne ka mann nahi"])
def test_the_live_talk_listens_for_despair_in_every_language(words):
    go = day()
    go("promise", "x", losses="1"); go("confirm")
    out = go("heard", words)
    assert out["result"]["care"] and out["view"]["care"] and not go("heard", "aaj loss hua")["result"]["care"]


def test_numbers_are_covered_before_prism_reads_a_reason(monkeypatch):
    seen = []
    monkeypatch.setattr(before, "judge", lambda text, q: seen.append(text) or {k: {"noul": .01} for k in q})
    before.take("call 98765 43210, account 123456789012 wale ne bola", True)
    assert "98765" not in seen[0] and "123456789012" not in seen[0]


def test_the_message_for_home_never_claims_a_number():
    page = (HERE / "page.html").read_text("utf-8")
    part = page[page.index("function afterwards(s)"):page.index("$('thenDone').onclick")]
    assert "max_losses}" not in part and "hidden=care||over" in part and "h.trades>r.max_trades" not in part and "s.hisaab.trades>r.max_trades" in part


def test_an_old_mistake_of_the_same_kind_is_shown_before_a_new_trade_and_never_leaves_the_browser():
    import re
    from apna_circuit import notes
    page = open("apna_circuit/page.html", encoding="utf-8").read()
    same = page[page.index("const SAME="):page.index("const wrote=")]
    assert set(re.findall(r"(\w+):\[", same)) <= set(before.SIGNS) and set(re.findall(r"'(\w+)'", same)) <= set(notes.KINDS)
    at = page.index("const wrote=")
    code = page[at:page.index("\n", at)]
    old = page[page.index("function oldNotes()"):page.index("function morningNote()")]
    assert "oldNotes()" in code and "localStorage.notes" in old and "!x.care" in old and "GRIM" in old and not any(x in code + old for x in ("post(", "fetch("))
