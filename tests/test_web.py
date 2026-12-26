import json
import threading
import urllib.error
import urllib.request
from http.server import ThreadingHTTPServer

import pytest

from apna_circuit import sarvam, web


@pytest.fixture(autouse=True)
def clean(monkeypatch):
    monkeypatch.delenv("SARVAM_API_KEY", raising=False)
    monkeypatch.setattr(web, "METER", web.Meter())


def day():
    state = {"token": None}

    def go(path, text="", who="1.1.1.1", prices=None, **q):
        r = web.run({"do": "/api/" + path, "text": text, "q": q, "state": state["token"], "prices": prices}, who)
        state["token"] = r["state"]
        return r
    go.state = state
    return go


def to_limit(go, keep=False):
    go("promise", "Agar do loss hue, toh main band karunga, kyunki ghar ka paisa hai", losses=2)
    go("confirm")
    if keep:
        go("order", symbol="NIFTY PE", side="buy")
    for _ in range(2):
        go("order", symbol="NIFTY CE", side="buy", prices={"NIFTY CE": 120})
        r = go("order", symbol="NIFTY CE", side="sell", prices={"NIFTY CE": 100})
    return r["view"]


def test_whole_day_without_the_server_remembering_anything():
    go = day()
    v = to_limit(go, keep=True)
    assert v["state"] == "close_first" and v["ringing"] and v["hisaab"]["result"] == -3000
    with pytest.raises(web.Refused):
        go("order", symbol="NIFTY CE", side="buy")
    assert go("pick")["result"]["reason"] == "ghar ka paisa hai"
    assert "ghar ka paisa hai" in go("answer", "bas ek aur")["result"]["text"]
    assert go("order", symbol="NIFTY PE", side="sell")["view"]["state"] == "locked"
    assert go("state")["view"]["state"] == "locked"


def test_two_visitors_do_not_share_a_day():
    a, b = day(), day()
    to_limit(a)
    assert b("state")["view"]["promise"] is None


def test_a_changed_token_is_refused():
    go = day(); to_limit(go)
    body, mark = go.state["token"].split(".")
    for bad in (body[:-4] + "AAAA." + mark, body + ".0", "x", "", 5, {"a": 1}):
        assert web.unseal(bad) is None


def test_yesterdays_day_starts_clean(monkeypatch):
    go = day(); to_limit(go)
    d = web.unseal(go.state["token"]); d["today"] = "2020-01-01"
    assert web.unseal(web.seal(d)) is None


def fake(calls):
    def post(path, **kw):
        calls.append(path)
        if path == "/text-to-speech":
            return {"audios": ["AAAA"]}
        if path == "/v2/systemone":
            return {"answers": {"danger": {"noul": 0.02}}}
        if path == "/translate":
            return {"translated_text": "[" + kw["json"]["target_language_code"] + "] " + kw["json"]["input"]}
        name = kw["json"]["response_format"]["json_schema"]["name"]
        out = ({"max_losses": 2, "max_daily_loss": None, "max_trades": None, "stop_time": None, "why": None} if name == "trading_rules"
               else {"kind": "continue", "excuse": "small", "words": ""})
        return {"choices": [{"message": {"content": json.dumps(out)}}]}
    return post


def test_credits_run_out_gently(monkeypatch):
    monkeypatch.setenv("SARVAM_API_KEY", "k"); calls = []
    monkeypatch.setattr(sarvam, "_post", fake(calls))
    go = day(); to_limit(go)
    for _ in range(web.PER_VISIT + 5):
        r = go("answer", "bas ek aur")
    used = len(calls)
    go("answer", "bas ek aur"); go("new")
    assert len(calls) == used and r["view"]["live"] is False and go("state")["view"]["live"] is False
    assert used <= web.PER_VISIT * 3


def test_new_visits_from_one_address_are_capped_too(monkeypatch):
    monkeypatch.setenv("SARVAM_API_KEY", "k"); calls = []
    monkeypatch.setattr(sarvam, "_post", fake(calls))
    for _ in range(web.PER_HOUR + 20):
        day()("promise", "do loss")
    assert calls.count("/v1/chat/completions") == web.PER_HOUR
    day()("promise", "do loss", who="2.2.2.2")
    assert calls.count("/v1/chat/completions") == web.PER_HOUR + 1


def test_switch_turns_sarvam_off(monkeypatch):
    monkeypatch.setenv("SARVAM_API_KEY", "k"); monkeypatch.setenv("LIVE", "off")
    monkeypatch.setattr(sarvam, "_post", lambda *a, **k: 1 / 0)
    assert day()("promise", "do loss", losses=2)["view"]["live"] is False


@pytest.mark.parametrize("p", [{"NIFTY CE": 1e9}, {"NIFTY CE": "9"}, {"NIFTY CE": True}, {"NIFTY CE": float("nan")}, [], "x", {"X": 1}])
def test_odd_prices_are_ignored(p):
    assert day()("state", prices=p)["view"]["market"][0]["price"] == 120.0


def test_over_http():
    s = ThreadingHTTPServer(("127.0.0.1", 0), web.handler)
    threading.Thread(target=s.serve_forever, daemon=True).start()
    host = f"127.0.0.1:{s.server_port}"

    def go(body, origin=f"http://{host}"):
        r = urllib.request.Request(f"http://{host}/api/do", data=body, headers={"Origin": origin, "Content-Type": "application/json"})
        try:
            with urllib.request.urlopen(r, timeout=5) as x:
                return x.status, json.loads(x.read())
        except urllib.error.HTTPError as e:
            return e.code, json.loads(e.read())
    assert go(b'{"do":"/api/state"}')[0] == 200
    assert go(b'{"do":"/api/state"}', "https://evil.example")[0] == 403
    for bad in (b"{", b"[]", b'{"do":"/api/nope"}', b'{"do":"/api/promise","audio":"***"}', b'{"do":"/api/promise","q":{"losses":"abc"}}', b"\xff"):
        assert go(bad)[0] == 400, bad
    s.shutdown()


def test_a_visitors_own_key_is_used_and_not_kept(monkeypatch):
    monkeypatch.setenv("SARVAM_API_KEY", "ours"); monkeypatch.setenv("LIVE", "off"); used = []

    class Reply:
        ok, status_code, text = True, 200, ""

        def __init__(self, body): self.json = lambda: body

    def post(url, headers, timeout, **kw):
        used.append(headers["api-subscription-key"])
        return Reply(fake([])(url.replace(sarvam.BASE, ""), **kw))
    monkeypatch.setattr(sarvam.HTTP, "post", post)
    out = web.run({"do": "/api/key"}, "1.1.1.1", "their_key_123")
    assert out["view"]["live"] and used == ["their_key_123"]
    out = web.run({"do": "/api/promise", "text": "do loss", "q": {"lang": "ta"}, "state": out["state"]}, "1.1.1.1", "their_key_123")
    assert len(used) >= 3 and set(used) == {"their_key_123"}                            # also in the worker threads
    assert "their_key_123" not in json.dumps(out) and "their_key_123" not in json.dumps(web.unseal(out["state"]))
    assert web.run({"do": "/api/state", "state": out["state"]}, "1.1.1.1")["view"]["live"] is False      # gone next time


def test_a_refused_key_is_explained_and_never_printed(monkeypatch, capsys):
    class No:
        ok, status_code, text = False, 403, "bad key their_key_123"
    monkeypatch.setattr(sarvam.HTTP, "post", lambda *a, **k: No())
    with pytest.raises(sarvam.SarvamError) as e:
        web.run({"do": "/api/key"}, "1.1.1.1", "their_key_123")
    assert e.value.status == 403 and "their_key_123" not in str(e.value)
    for bad in ("short", "has space in it", "line\nbreak-abc"):
        with pytest.raises(ValueError):
            web.run({"do": "/api/key"}, "1.1.1.1", bad)


def test_the_page_is_told_when_a_key_is_needed(monkeypatch):
    monkeypatch.setenv("SARVAM_API_KEY", "ours")
    assert web.run({"do": "/api/state"}, "9.9.9.9")["view"]["key"] == "trial"
    assert web.run({"do": "/api/state"}, "9.9.9.9", "their_key_123")["view"]["key"] == "own"
    monkeypatch.setenv("LIVE", "off")
    assert web.run({"do": "/api/state"}, "9.9.9.9")["view"]["key"] == "needed"
