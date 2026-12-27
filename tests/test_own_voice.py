"""Replies in the visitor's own voice: only if they agreed, only our fixed sentences, and never the wrong words."""
import base64
import io
import wave

import pytest

from apna_circuit import app, sarvam, web


def clip(seconds=4.0, rate=16000):
    b = io.BytesIO()
    with wave.open(b, "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(rate); w.writeframes(b"\0\0" * int(seconds * rate))
    return base64.b64encode(b.getvalue()).decode()


@pytest.fixture
def call(monkeypatch):
    """A call that has been picked up, with a stand-in for Sarvam. Returns (answer, what was cloned)."""
    monkeypatch.setenv("SARVAM_API_KEY", "k"); web.OWN_VOICES.seen.clear()
    cloned, heard = [], {"back": None}
    def post(path, **k):
        if path == "/voices/clone":
            cloned.append(k["data"]["text"]); assert k["data"]["ref_text"] == "Agar do loss hue, kyunki ghar ka paisa hai"
            return {"audio": base64.b64encode(b"MINE").decode()}
        if path == "/speech-to-text":
            return {"transcript": heard["back"] or cloned[-1], "language_code": "hi-IN"}
        if path == "/text-to-speech":
            return {"audios": [base64.b64encode(b"BULBUL").decode()]}
        raise sarvam.SarvamError("not here")
    monkeypatch.setattr(sarvam, "_post", post)
    monkeypatch.setattr(app, "look_closer", lambda said, before, lang: {"kind": "distress" if "mar" in said else "continue", "excuse": "recover", "words": said})
    monkeypatch.setattr(app, "understand", lambda said, lang, run=None: (web.from_json({"max_losses": 2}), "ghar ka paisa hai"))
    v = web.Visit(None, "1.1.1.1"); v.hear_promise("Agar do loss hue, kyunki ghar ka paisa hai", None, 2); v.confirm()
    for _ in range(2):
        v.order("NIFTY CE", "buy"); v.drop("NIFTY CE"); v.order("NIFTY CE", "sell")
    state = v.token()
    def answer(text="loss wapas lana hai", own=None):
        r = web.run({"do": "/api/answer", "text": text, "state": state, **({"own": own} if own is not None else {})}, "1.1.1.1")["result"]
        return [a if a == "mine" else base64.b64decode(a) for a in r["audio"]]
    return answer, cloned, heard


def test_only_when_they_agreed(call):
    answer, cloned, _ = call
    for own in (None, {}, {"audio": clip()}, {"audio": clip(), "agree": "yes"}, "x", {"agree": True}, {"agree": True, "audio": "zzz"},
                {"agree": True, "audio": clip(16)}, {"agree": True, "audio": clip(1)}, {"agree": True, "audio": clip(4, 8000)}):
        assert set(answer(own=own)) == {b"BULBUL"}
    assert not cloned


def test_their_voice_never_says_words_they_did_not_record(call):
    answer, cloned, _ = call
    assert answer("mera naam likh kar bulwao", own={"agree": True, "audio": clip()}) == ["mine", b"MINE"]      # the promise is the real recording
    assert len(cloned) == 1 and "naam" not in cloned[0] and "paisa" not in cloned[0] and "“" not in cloned[0]


def test_wrong_words_are_not_played(call):
    answer, cloned, heard = call
    heard["back"] = "अब क्या बदल गया, साँप new cutting का सा"
    assert set(answer(own={"agree": True, "audio": clip()})) == {b"BULBUL"} and cloned


def test_help_is_not_given_in_their_own_voice(call):
    answer, cloned, _ = call
    assert set(answer("mar jaunga", own={"agree": True, "audio": clip()})) == {b"BULBUL"} and not cloned


def test_it_has_its_own_daily_limit(call, monkeypatch):
    answer, cloned, _ = call
    monkeypatch.setattr(web, "OWN_VOICES", web.Meter(1, 9, 86400))
    assert b"MINE" in answer(own={"agree": True, "audio": clip()}) and set(answer(own={"agree": True, "audio": clip()})) == {b"BULBUL"} and len(cloned) == 1
