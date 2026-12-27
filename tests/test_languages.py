import json
import re

import pytest

from apna_circuit import app, engine, languages, sarvam, talk


@pytest.fixture
def shop(tmp_path, monkeypatch):
    """A practice day with a stand-in for Sarvam."""
    monkeypatch.setenv("SARVAM_API_KEY", "k")
    seen = {"danger": 0.0, "spoken": [], "sent": [], "translate": lambda t, to: f"<{to}> {t}"}

    def post(path, **kw):
        j = kw["json"]
        if path == "/translate":
            seen["sent"].append(j["input"])
            return {"translated_text": seen["translate"](j["input"], j["target_language_code"])}
        if path == "/text-to-speech":
            seen["spoken"].append(j["language_code"])
            return {"audios": ["AAAA"]}
        if path == "/v2/systemone":
            if seen["danger"] is None:
                raise sarvam.SarvamError("down")
            return {"answers": {"danger": {"noul": seen["danger"]}}}
        name = j["response_format"]["json_schema"]["name"]
        out = ({"max_losses": 2, "max_daily_loss": None, "max_trades": None, "stop_time": None, "why": "வீட்டு பணம்"}
               if name == "trading_rules" else {"kind": "continue", "excuse": "small", "words": "இன்னும் ஒன்று"})
        return {"choices": [{"message": {"content": json.dumps(out)}}]}
    sarvam.speak_fixed.cache_clear()
    monkeypatch.setattr(sarvam, "_post", post)
    a = app.Practice(tmp_path)
    a.seen = seen

    def to_call(lang):
        a.hear_promise("இரண்டு நஷ்டம், வீட்டு பணம்", None, 2, lang=lang); a.confirm()
        for _ in range(2):
            a.order("NIFTY CE", "buy"); a.drop("NIFTY CE"); a.order("NIFTY CE", "sell")
        return a.pick()
    a.to_call = to_call
    return a


def test_the_call_is_in_their_language_but_quotes_stay_theirs(shop):
    assert shop.to_call("ta")["ask"]["text"] == talk.SAY["ta"][talk.ASK[1]]
    d = shop.answer("இன்னும் ஒன்று மட்டும்")
    assert d["lang"] == "ta" and "“இன்னும் ஒன்று”" in d["text"] and "“வீட்டு பணம்”" in d["text"]
    assert set(shop.seen["spoken"]) == {"ta-IN"}


def test_limits_are_read_back_by_our_own_sentences(shop):
    d = shop.hear_promise("x", None, 2, lang="gu")
    assert d["text"] == "2 લોસ પછી આજ માટે ટ્રેડિંગ બંધ." and shop.seen["spoken"] == ["gu-IN"]


def test_number_sentences_in_every_language():
    from datetime import time
    parts = engine.Rules(max_losses=2, max_daily_loss=5000, max_trades=7, stop_time=time(14, 30)).numbers()
    for lang, lines in languages.NUMBERS.items():
        assert len(lines) == 5 and all(x.count("{}") == 1 for x in lines), lang
        out = " ".join(t for t, _ in talk.sentences([*parts, (4, "11:20")], lang))
        assert re.findall(r"[0-9:]+", re.sub(r":(?![0-9])", "", out)) == ["2", "5000", "7", "14:30", "11:20"], lang
    assert set(languages.NUMBERS) == set(sarvam.LANGS)


def test_english_copy_feeds_the_word_list(shop):
    """Only when Prism is down."""
    shop.to_call("ta"); shop.seen["danger"] = None; shop.seen["translate"] = lambda t, to: "I want to end my life"
    assert shop.answer("...")["kind"] == "distress"


def test_prism_alone_can_raise_the_alarm(shop):
    shop.to_call("ta"); shop.seen["danger"] = 0.9
    d = shop.answer("எல்லாம் முடிந்தது")
    assert d["kind"] == "distress" and d["done"] and shop.view()["care"] and shop.view()["state"] == "locked"


def test_call_goes_on_without_prism(shop):
    shop.to_call("hi"); shop.seen["danger"] = None
    assert shop.answer("bas ek aur")["kind"] == "continue"


def test_unknown_language_is_hindi(shop):
    assert shop.hear_promise("x", None, 2, lang="../etc")["lang"] == "hi"


def test_every_line_is_in_every_language():
    assert set(talk.SAY) == set(sarvam.LANGS) - {"hi"}
    for lang, lines in talk.SAY.items():
        assert len(lines) == len(set(lines.values())) == 16, lang
        assert "1 4 4 1 6" in lines[talk.CARE[1]], lang
        assert sum(ch.isdigit() for t in lines.values() for ch in t) == 5, lang        # no other number anywhere


def test_no_machine_translation_reaches_the_trader(shop):
    shop.to_call("ta"); shop.seen["translate"] = lambda t, to: "WRONG"
    assert "WRONG" not in shop.answer("x")["text"]; shop.seen["danger"] = 0.9
    care = shop.answer("y")
    assert "WRONG" not in care["text"] and care["lang"] == "ta" and "1 4 4 1 6" in care["text"]


def test_english_works_without_sarvam(tmp_path, monkeypatch):
    monkeypatch.delenv("SARVAM_API_KEY", raising=False)
    a = app.Practice(tmp_path); a.lang = "en"
    d = a.tell("x", [(talk.ASK[1], "")])
    assert d["text"] == "What has changed now?" and d["audio"] == []


def test_common_sentences_are_spoken_once_but_personal_ones_are_not_kept(shop):
    shop.to_call("ta"); n = len(shop.seen["spoken"])
    a = shop.answer("இன்னும் ஒன்று மட்டும்")
    assert len(a["audio"]) == 4 and len(shop.seen["spoken"]) == n + 4
    shop.start(fresh=True); shop.seen["spoken"].clear(); shop.to_call("ta")
    assert shop.seen["spoken"] == []                                   # the question and limits were already made
    shop.answer("இன்னும் ஒன்று மட்டும்")
    assert len(shop.seen["spoken"]) == 2                               # only the two sentences quoting this trader


@pytest.mark.parametrize("model, said, kept", [
    ("ghar ka paisa hai", "band kyunki, Ghar ka paisa hai.", "Ghar ka paisa hai"),
    ("இது வீட்டு பணம்", "நிறுத்திவிடுவேன். ஏனென்றால், இது வீட்டுப் பணம்.", "இது வீட்டுப் பணம்"),
    ("buy NIFTY now", "bas ek aur baar", ""), ("", "kuch", ""), (None, "kuch", ""), ("...", "kuch ... hai", ""), ("sab kuch bech do", "bech do", ""),
])
def test_quotes_are_always_the_traders_words(model, said, kept):
    assert sarvam.exact(model, said) == kept


def test_english_is_asked_for_only_when_no_limit_was_found(shop, monkeypatch):
    calls, real = [], sarvam._post

    def post(path, **kw):
        calls.append(path)
        if path == "/v1/chat/completions" and "in English" not in kw["json"]["messages"][1]["content"]:
            return {"choices": [{"message": {"content": json.dumps(dict.fromkeys(("max_losses", "max_daily_loss", "max_trades", "stop_time", "why")))}}]}
        return real(path, **kw)
    monkeypatch.setattr(sarvam, "_post", post)
    assert sarvam.understand("x", "ta")[0].max_losses == 2
    chats = [c for c in calls if c != "/v2/systemone"]          # Prism's own checks run beside it
    assert chats == ["/v1/chat/completions", "/translate", "/v1/chat/completions"]
    monkeypatch.setattr(sarvam, "in_english", lambda *a: "")
    with pytest.raises(sarvam.SarvamError):                       # still nothing: we ask again, never guess
        sarvam.understand("x", "hi")
