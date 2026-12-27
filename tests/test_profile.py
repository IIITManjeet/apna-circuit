"""Picture and voice choices."""
import json
import re
from pathlib import Path

from apna_circuit import app, sarvam, talk, web

HERE = Path(app.__file__).parent


def test_every_choice_on_the_page_exists():
    html = (HERE / "profile.html").read_text("utf-8")
    faces, voices = re.findall(r'name="avatar" value="([\w-]+)"', html), re.findall(r'name="voice" value="(\w+)"', html)
    assert faces[0] == "bablu" and len(faces) >= 10 and all((HERE / "static" / f"a-{f}.svg").is_file() for f in faces)
    assert set(voices) == set(sarvam.VOICES) and len(sarvam.WOMEN) == 2


def test_the_chosen_voice_speaks_the_whole_day(monkeypatch):
    monkeypatch.setenv("SARVAM_API_KEY", "k"); sarvam.speak_fixed.cache_clear(); heard = []
    def post(path, **kw):
        if path == "/text-to-speech": heard.append((kw["json"]["speaker"], kw["json"]["text"])); return {"audios": ["AA"]}
        if path == "/v2/systemone": return {"answers": {"danger": {"noul": .01}}}
        if kw["json"]["response_format"]["json_schema"]["name"] == "answer": return {"choices": [{"message": {"content": json.dumps({"kind": "continue", "excuse": "market", "words": "market"})}}]}
        return {"choices": [{"message": {"content": json.dumps({"max_losses": 1, "max_daily_loss": None, "max_trades": None, "stop_time": None, "why": None})}}]}
    monkeypatch.setattr(sarvam, "_post", post); monkeypatch.setattr(web, "METER", web.Meter())
    state = None
    def go(do, text="", **q):
        nonlocal state
        out = web.run({"do": "/api/" + do, "state": state, "q": q, "text": text}, "7.7.7.7"); state = out["state"]; return out["result"]
    go("promise", "ek loss ke baad band", lang="hi", voice="roopa"); go("confirm"); go("order", symbol="NIFTY CE", side="buy"); go("drop", symbol="NIFTY CE"); go("order", symbol="NIFTY CE", side="sell"); go("pick")
    said = go("answer", "market upar jayega")
    assert {s for s, _ in heard} == {"roopa_hi_companion"}
    assert "कहती" in said["voice"] and "कहता" not in said["voice"] and "kehti" in said["text"]
    state = None; heard.clear(); go("promise", "ek loss ke baad band", lang="hi", voice="nobody")
    assert {s for s, _ in heard} == {sarvam.VOICE}


def test_the_traders_words_are_not_changed_by_the_voice():
    assert talk.as_woman("Market par main kuch nahi kehta. “main kuch nahi kehta”.") == "Market par main kuch nahi kehti. “main kuch nahi kehta”."


def test_the_profile_picture_style_stays_in_the_header():
    page = (HERE / "page.html").read_text("utf-8")                # a chat bubble is also called "me"
    assert not re.search(r"(?<![\w. ])\.me( img)?\{", page)


def test_no_profile_is_shown_or_passed_on_without_its_account():
    """A tester saw a profile picture before signing in, and a second email got the first one's picture."""
    html, site, acc, page = ((HERE / f).read_text("utf-8") for f in ("profile.html", "static/site.js", "static/account.js", "page.html"))
    assert '<form id="prefs" hidden>' in html and '<p id="mineLink" hidden>' in html
    assert "...(p.who && p)" in site and "if(m.who)chosen=" in page
    assert "delete localStorage.profile" in acc and "here" not in acc[acc.index("async function together"):acc.index("account.ready")].split("*/")[-1].split("face();")[0].replace("where", "")
    for f in ("home", "check", "learn", "notes", "profile"):
        assert 'id="me"' in (HERE / f"{f}.html").read_text("utf-8") and '<img src="/static/i-person.svg"' in (HERE / f"{f}.html").read_text("utf-8")


def test_the_promise_says_what_will_be_counted():
    page, en = (HERE / "page.html").read_text("utf-8"), (HERE / "static/english.js").read_text("utf-8")
    for x in ("Loss wale trade", "Kul trade", "Har trade ginega, jeeta hua bhi."):
        assert x in page and x in en
