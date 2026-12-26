"""Checking a screenshot. shots.json holds what Sarvam Vision really answered for six made-up chat screenshots."""
import base64
import json
from pathlib import Path

import pytest

from apna_circuit import check, people, sarvam, web

SHOTS = json.loads((Path(__file__).parent / "shots.json").read_text("utf-8"))
JPEG = base64.b64encode(b"\xff\xd8 picture").decode()


@pytest.fixture
def vision(monkeypatch):
    state = {"shot": "hinglish", "wait": 2, "end": "completed", "sent": 0}

    def post(path, **k):
        state["sent"] += 1
        assert path == "/doc-ai/v1/job/parse"
        return {"job_id": "0190-abc", "status": "pending"}

    def get(path):
        if path.endswith("/results"):
            return SHOTS[state["shot"]]
        state["wait"] -= 1
        return {"status": "running" if state["wait"] > 0 else state["end"]}
    monkeypatch.setenv("SARVAM_API_KEY", "k"); monkeypatch.setattr(sarvam, "_post", post); monkeypatch.setattr(sarvam, "_get", get); monkeypatch.setattr(sarvam, "sleep", lambda s: None)
    monkeypatch.setattr(check, "judge", lambda text, q: (_ for _ in ()).throw(sarvam.SarvamError("down")))       # the fixed rules alone
    monkeypatch.setattr(web, "GUEST_SHOTS", web.Meter(1, 60, 86400)); monkeypatch.setattr(web, "SHOTS", web.Meter(5, 100, 86400))
    return state


def ask(who="9.9.9.9", token="", image=JPEG):
    return web.run({"do": "/api/check", "image": image}, who, "", token)["result"]


def test_the_words_come_back_without_the_clock(vision):
    text = sarvam.read_picture(b"x")
    assert "Aapka balance ₹4,20,000 hai. Withdraw karne ke liye pehle 18% tax star.trade@okbank par bhejiye." in text
    assert "10:2" not in text and text.startswith("Unknown number\n")
    vision["shot"] = "tamil"
    assert "5,000 ரூபாய் கட்டணம்" in sarvam.read_picture(b"x")


def test_a_scam_screenshot_is_caught(vision):
    d = ask()
    assert d["level"] == "stop" and "unlock" in {s["sign"] for s in d["signs"]} and d["upi"][0]["id"] == "star.trade@okbank"


def test_one_free_then_sign_in(vision, monkeypatch):
    ask()
    with pytest.raises(ValueError, match="free screenshot khatam"):
        ask()
    assert vision["sent"] == 1
    monkeypatch.setattr(people, "take_turn", lambda t: 5 if t == "a.b.c" else None)
    for _ in range(5):
        ask(token="a.b.c")
    for token in ("a.b.c", "fake"):
        with pytest.raises(ValueError):
            ask(token=token)
    assert vision["sent"] == 6


@pytest.mark.parametrize("image", ["AAAA", base64.b64encode(b"\xff\xd8" + b"x" * 1_700_001).decode()])
def test_other_files_are_refused_before_any_cost(vision, image):
    with pytest.raises(ValueError):
        ask(image=image)
    assert vision["sent"] == 0


def test_a_picture_that_fails_or_never_ends(vision):
    vision["end"] = "failed"
    with pytest.raises(sarvam.SarvamError):
        sarvam.read_picture(b"x")
    vision.update(wait=10**6)
    with pytest.raises(sarvam.SarvamError, match="running"):
        sarvam.read_picture(b"x", patience=0)
