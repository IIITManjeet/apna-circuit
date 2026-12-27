import base64
import json
import re
from pathlib import Path

import pytest

from apna_circuit import app, news, notes, sarvam, web

HERE = Path(app.__file__).parent


@pytest.mark.parametrize("text, kind", [("loss recover karne ke liye phir trade", "chase"), ("stop loss nahi lagaya", "no_exit"), ("Telegram tip par liya", "tip"), ("kuch hua", "other")])
def test_notes_work_without_sarvam(text, kind):
    assert notes.take(text, False, None) == {"text": text, "kind": kind, "vector": None, "care": False}


def fake(danger=0.01, kind="chase", vector=None):
    def post(path, **kw):
        if path == "/v2/embeddings":
            if vector == "down":
                raise sarvam.SarvamError("down")
            return {"data": [{"index": 0, "embedding": vector or [0.5, -1.0] * 384}]}
        if path == "/v2/systemone":
            return {"answers": {"danger": {"noul": danger}}}
        return {"choices": [{"message": {"content": json.dumps({"kind": kind, "gist": "traded to win back a loss"})}}]}
    return post


def test_a_note_gets_a_pattern_and_a_small_vector(monkeypatch):
    monkeypatch.setenv("SARVAM_API_KEY", "k"); monkeypatch.setattr(sarvam, "_post", fake())
    d = web.run({"do": "/api/note", "text": "phir se trade"}, "3.3.3.3")["result"]
    assert d["kind"] == "chase" and not d["care"] and base64.b64decode(d["vector"])[:2] == bytes([64, 129])
    monkeypatch.setattr(sarvam, "_post", fake(danger=0.9, kind="nonsense", vector="down"))
    d = web.run({"do": "/api/note", "text": "phir se trade"}, "3.3.3.3")["result"]
    assert d["care"] and d["kind"] == "other" and d["vector"] is None


@pytest.mark.parametrize("bad", [[], [0.0] * 768, [float("nan")] * 768, [1.0] * 10])
def test_unusable_vectors_are_refused(bad):
    with pytest.raises(sarvam.SarvamError):
        notes.pack(bad)


def rss(*items):
    return ("<rss><channel>" + "".join(f"<item><title>{t}</title><link>{u}</link><pubDate>{d}</pubDate></item>" for t, u, d in items) + "</channel></rss>").encode()


def test_news_keeps_rules_and_drops_named_people_and_other_sites():
    got = news.parse("SEBI", rss(
        ("New circular", "https://www.sebi.gov.in/legal/circulars/dec-2026/x_1.html", "23 Dec, 2026 +0530"),
        ("Order against a person", "https://www.sebi.gov.in/enforcement/orders/dec-2026/y_2.html", "23 Dec, 2026 +0530"),
        ("Trap", "https://evil.example/www.sebi.gov.in/legal/circulars/", "23 Dec, 2026 +0530"),
        ("Script", "javascript:alert(1)", "23 Dec, 2026 +0530")))
    assert [(x["title"], x["day"]) for x in got] == [("New circular", "2026-12-23")]
    got = news.parse("RBI", rss(("Auction of 91-Day Treasury Bills", "https://www.rbi.org.in/a", "Thu, 24 Dec 2026 17:15:00"), ("RBI Bulletin", "http://www.rbi.org.in/b", "Thu, 24 Dec 2026 18:20:00")))
    assert got == [{"from": "RBI", "title": "RBI Bulletin", "link": "https://www.rbi.org.in/b", "day": "2026-12-24"}]


def test_news_down_is_not_an_error(monkeypatch):
    def broken(*a, **k): raise news.requests.ConnectionError()
    monkeypatch.setattr(news.requests, "get", broken); monkeypatch.setattr(news, "_kept", {"at": 0.0, "items": []})
    assert news.latest() == []


def test_pages_and_lessons_fit_together():
    lib = (HERE / "static/library.js").read_text()
    ids = re.findall(r"\{ id: '(\w+)'", lib)
    assert len(ids) == len(set(ids)) == 13 and f"{len(ids)} short lessons" in (HERE / "learn.html").read_text()
    assert set(re.findall(r"^  ?(\w+): \[\{|, (\w+): \[\{", lib, re.M)) and all(f"{k}: [" in lib for k in notes.KINDS)
    figures = (HERE / "static/figures.js").read_text()
    assert all(f"  {i}(g, mini" in figures for i in ids)                    # a picture for every lesson
    used = set(re.findall(r"/learn#(\w+)", "".join(p.read_text() for p in HERE.glob("*.html")))) | set(re.findall(r"\}, '(\w+)'\]", lib))
    assert used <= set(ids)
    assert app.LOT == 65 and "65 units" in lib and f"65 @" in (HERE / "page.html").read_text()


def test_every_picture_the_pages_ask_for_exists():
    text = "".join(p.read_text() for p in [*HERE.glob("*.html"), *(HERE / "static").glob("*.js")])
    asked = set(re.findall(r"/static/([\w-]+\.\w+)", text))
    assert not [a for a in asked if not (HERE / "static" / a).is_file()]


def spoken_note(monkeypatch, reply, danger=0.01):
    seen, other = [], fake(danger=danger)
    def post(path, **kw):
        seen.append((path, kw))
        if path == "/v2/dictate":
            if isinstance(reply, Exception):
                raise reply
            return reply
        if path == "/speech-to-text":
            return {"transcript": "umm loss recover karna tha"}
        return other(path, **kw)
    monkeypatch.setenv("SARVAM_API_KEY", "k"); monkeypatch.setattr(sarvam, "_post", post); monkeypatch.setattr(web, "METER", web.Meter()); monkeypatch.setattr(web, "DAILY", web.Meter(160, 10**9, 86400))
    out = web.run({"do": "/api/note", "audio": base64.b64encode(b"x" * 400).decode(), "kind": "audio/webm"}, "3.3.3.9")["result"]
    return out, seen


def test_a_spoken_note_is_kept_clean_but_judged_as_it_was_said(monkeypatch):
    out, seen = spoken_note(monkeypatch, {"text": "Loss recover karna tha.", "transcript": "umm matlab loss loss recover karna tha"})
    assert out["text"] == "Loss recover karna tha." and [p for p, _ in seen].count("/speech-to-text") == 0
    assert "umm matlab" in str([kw for p, kw in seen if p == "/v2/systemone"])


def test_words_of_despair_are_never_tidied_away(monkeypatch):
    out, _ = spoken_note(monkeypatch, {"text": "Aaj loss hua.", "transcript": "aaj loss hua, main mar jaunga"}, danger=0.9)
    assert out["care"] and "mar jaunga" in out["text"]


@pytest.mark.parametrize("reply", [sarvam.SarvamError("down"), {"text": "", "transcript": ""}, {}])
def test_without_dictate_the_note_is_still_heard(monkeypatch, reply):
    out, _ = spoken_note(monkeypatch, reply)
    assert out["text"] == "umm loss recover karna tha"
