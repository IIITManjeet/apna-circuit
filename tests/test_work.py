"""The page may only name a model that really answered in this request."""
from apna_circuit import sarvam, web


class Reply:
    ok, status_code = True, 200

    def __init__(self, body): self.json = lambda: body


def test_only_models_that_ran_are_named(monkeypatch):
    from test_web import fake
    monkeypatch.setenv("SARVAM_API_KEY", "k"); monkeypatch.setattr(web, "METER", web.Meter())
    monkeypatch.setattr(sarvam.HTTP, "post", lambda url, **k: Reply(fake([])(url.replace(sarvam.BASE, ""), **{x: y for x, y in k.items() if x not in ("headers", "timeout")})))
    out = web.run({"do": "/api/promise", "text": "do loss ke baad band", "q": {"lang": "hi"}}, "1.1.1.1")
    assert "llm" in out["work"]["models"] and "saaras" not in out["work"]["models"] and out["work"]["seconds"] >= 0
    assert "work" not in web.run({"do": "/api/state", "state": out["state"]}, "1.1.1.1")
    assert sarvam.WORKED.get() is None


def test_nothing_is_claimed_when_sarvam_is_off(monkeypatch):
    monkeypatch.setenv("LIVE", "off")
    assert "work" not in web.run({"do": "/api/promise", "text": "x", "q": {"losses": "2"}}, "1.1.1.1")
    assert "work" not in web.run({"do": "/api/check", "text": "guaranteed profit"}, "1.1.1.1")


def test_every_model_we_call_has_a_name():
    import re
    from pathlib import Path
    code = Path(sarvam.__file__).read_text("utf-8")
    assert set(re.findall(r'_post\("([^"]+)"', code)) == set(sarvam.MODELS)
