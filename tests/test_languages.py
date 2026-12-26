import json

import pytest

from apna_circuit import app, sarvam, talk


@pytest.fixture
def shop(tmp_path, monkeypatch):
    """A practice day with a stand-in for Sarvam."""
    monkeypatch.setenv("SARVAM_API_KEY", "k")
    sarvam.translate.cache_clear()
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
    assert not any("ஒன்று" in t or "பணம்" in t for t in shop.seen["sent"])          # their words are never translated
    assert set(shop.seen["spoken"]) == {"ta-IN"}


def test_a_changed_number_falls_back_to_hindi(shop):
    shop.seen["translate"] = lambda t, to: t.replace("2", "3")
    d = shop.hear_promise("x", None, 2, lang="ta")
    assert d["lang"] == "hi" and "2 loss" in d["text"] and shop.seen["spoken"] == ["hi-IN"]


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


def test_the_call_itself_is_never_machine_translated(shop):
    shop.to_call("ta"); shop.seen["sent"].clear()
    shop.answer("x"); shop.seen["danger"] = 0.9
    care = shop.answer("y")
    assert shop.seen["sent"] == [] and care["lang"] == "ta" and "1 4 4 1 6" in care["text"]


def test_english_works_without_sarvam(tmp_path, monkeypatch):
    monkeypatch.delenv("SARVAM_API_KEY", raising=False)
    a = app.Practice(tmp_path); a.lang = "en"
    d = a.tell("x", "y", [(talk.ASK[1], "", "")])
    assert d["text"] == "What has changed now?" and d["audio"] is None
