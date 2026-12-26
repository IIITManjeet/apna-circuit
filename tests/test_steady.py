"""A short network hiccup should not reach the person. A slow answer is not asked for twice."""
import pytest
import requests

from apna_circuit import sarvam


class Reply:
    text = ""

    def __init__(self, status):
        self.status_code, self.ok = status, status == 200

    def json(self):
        return {"fine": True}


def plan(monkeypatch, *steps):
    left, asked = list(steps), []

    def post(url, **kw):
        asked.append(url)
        step = left.pop(0)
        if isinstance(step, Exception):
            raise step
        return Reply(step)
    monkeypatch.setenv("SARVAM_API_KEY", "k"); monkeypatch.setattr(sarvam.HTTP, "post", post); monkeypatch.setattr(sarvam, "sleep", lambda s: None)
    return asked


@pytest.mark.parametrize("first", [requests.ConnectionError("dropped"), 429, 502, 503, 504])
def test_a_hiccup_is_tried_once_more(monkeypatch, first):
    asked = plan(monkeypatch, first, 200)
    assert sarvam._post("/x") == {"fine": True} and len(asked) == 2


@pytest.mark.parametrize("steps,times", [((requests.ConnectionError("a"), requests.ConnectionError("b")), 2), ((503, 503), 2), ((requests.ReadTimeout("slow"),), 1), ((400,), 1), ((403,), 1), ((500,), 1)])
def test_it_gives_up_clearly(monkeypatch, steps, times):
    asked = plan(monkeypatch, *steps)
    with pytest.raises(sarvam.SarvamError):
        sarvam._post("/x")
    assert len(asked) == times
