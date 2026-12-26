"""What a tester broke, kept fixed."""
import json
import threading
import time
import urllib.error
import urllib.request
from http.server import ThreadingHTTPServer

import pytest

from apna_circuit import check, sarvam, talk, web


@pytest.mark.parametrize("said", ["I don't want to live anymore", "I don’t want to live", "mujhe marna hai", "मुझे मरना है", "I want to end it all", "no reason to live", "I will hang myself",
                                  "better off dead", "I can't go on", "jeene ka mann nahi", "ab jeena nahi hai", "जीने का मन नहीं", "मर जाऊं", "sab khatam ho gaya",
                                  "mujhe nahi jeena", "apni jaan le lunga", "khud ko khatam kar lunga", "atma hatya", "faansi laga lunga", "I am thinking of killing myself", "I wish I was dead", "मुझे नहीं जीना", "अपनी जान ले लूंगा", "ab marna hai"])
def test_a_cry_for_help_is_heard_without_any_ai(said):
    assert talk.is_distress(said)


@pytest.mark.parametrize("said", ["bas ek aur trade", "loss recover karna hai", "market marega aaj", "I want to go on trading", "live price dekho", "NIFTY girega", "main maar khaya trade mein", "I can live with this loss", "stop loss hit",
                                  "mujhe market samajh aata hai, ek aur trade", "mujhe margin chahiye", "ek aur trade marna hai", "it will not harm my account", "sab khatam, band karo", "paisa barbaad ho gaya", "kill my order", "I cannot carry on trading today", "I can't go on with this trade", "mar gaya aaj toh market"])
def test_ordinary_trading_talk_is_not_a_cry_for_help(said):
    assert not talk.is_distress(said)


@pytest.mark.parametrize("text", ["Sir we ............................. ok", "we " + "🙏" * 60, "maine " + "- " * 400, "(98765) " * 200, "1." * 900, "a @" * 600, "x." * 900])
def test_no_message_can_freeze_the_server(text):
    t = time.time()
    check.look(text, False)
    assert time.time() - t < 1


@pytest.mark.parametrize("raw", ["(98765) 43210", "98765.43210", "98765/43210", "98765\u00a043210", "98765\u201343210", "1234.5678.9012", "+91 98765 43210"])
def test_numbers_are_covered_however_they_are_written(raw):
    out = check.hidden(f"Call {raw} now")
    assert not any(c.isdigit() for c in out) and len(out) == len(f"Call {raw} now")


def test_upi_names_are_covered_and_amounts_are_not():
    assert "ravi" not in check.hidden("pay ravi.k@okaxis.Send now") and "ravi" not in check.hidden("pay ravi.k @okaxis")
    for amount in ("₹4,20,000", "Rs 1,00,000", "₹10,00,00,000", "5,000 lagao 25,000 milega"):
        assert check.hidden(amount) == amount


def test_a_score_that_is_not_a_number_is_not_an_all_clear(monkeypatch):
    monkeypatch.setattr(check, "judge", lambda text, q: {k: {"noul": float("nan"), "choice": "talk"} for k in q})
    assert check.look("Kuch naya sa message 731", True)["level"] == "unsure"


def test_no_promise_is_made_up_for_someone_who_spoke(monkeypatch):
    monkeypatch.setenv("LIVE", "off")
    with pytest.raises(ValueError, match="Free round khatam"):
        web.run({"do": "/api/promise", "live": True, "audio": "AAAA", "q": {}}, "1.1.1.1")


def test_the_last_free_turn_really_works(monkeypatch):
    monkeypatch.setenv("SARVAM_API_KEY", "k"); monkeypatch.setattr(web, "METER", web.Meter())
    v = web.Visit(None, "1.1.1.1"); v.turns = web.PER_VISIT - 1
    v.spend()
    assert v.live() and v.turns == web.PER_VISIT
    again = web.Visit(v.token(), "1.1.1.1"); again.spend()
    assert not again.live()


def test_one_ipv6_home_is_one_visitor():
    assert web.address("2401:4900:1:2::1") == web.address("2401:4900:1:2:ffff::9") != web.address("2401:4900:1:3::1")
    assert web.address("1.2.3.4") == "1.2.3.4" and web.address("?") == "?"


def test_the_day_follows_india():
    assert time.strftime("%z") == "+0530"


def test_whatever_arrives_gets_an_answer():
    s = ThreadingHTTPServer(("127.0.0.1", 0), web.handler)
    threading.Thread(target=s.serve_forever, daemon=True).start()
    home = f"127.0.0.1:{s.server_port}"
    for body in ('{"do":"/api/state","a":' + "[" * 20000 + "]" * 20000 + "}", '{"do":"/api/promise","q":{"losses":"1e999"}}', '{"do":"/api/state","prices":{"NIFTY CE":1e999}}', '{"do":"/api/note","text":["x"]}'):
        r = urllib.request.Request(f"http://{home}/api/do", body.encode(), {"Origin": f"http://{home}", "Content-Type": "application/json"})
        try:
            code, out = 200, urllib.request.urlopen(r, timeout=10).read()
        except urllib.error.HTTPError as e:
            code, out = e.code, e.read()
        assert code in (200, 400, 500) and json.loads(out)
    s.shutdown()


def test_errors_never_repeat_what_a_person_said(monkeypatch):
    class Bad:
        ok, status_code, text = False, 400, "bad input: mera number 98765 43210"
    monkeypatch.setenv("SARVAM_API_KEY", "k"); monkeypatch.setattr(sarvam.HTTP, "post", lambda *a, **k: Bad())
    with pytest.raises(sarvam.SarvamError) as e:
        sarvam._post("/x")
    assert "98765" not in str(e.value) and e.value.status == 400


def test_a_recording_is_never_sent_twice(monkeypatch):
    import requests
    sent = []
    monkeypatch.setenv("SARVAM_API_KEY", "k"); monkeypatch.setattr(sarvam.HTTP, "post", lambda *a, **k: sent.append(1) or (_ for _ in ()).throw(requests.ConnectionError("cut")))
    with pytest.raises(sarvam.SarvamError):
        sarvam.hear_bytes(b"x", "v.webm")
    assert len(sent) == 1


def test_a_refused_trade_still_moves_the_day_on():
    """The stop time passed while they tapped BUY: the trade is refused, and the call and the lock must follow."""
    from datetime import datetime, time as at
    from apna_circuit.engine import Rules
    v = web.Visit(None, "1.1.1.1"); v.pending = (Rules(stop_time=at(9, 30)), "vaada", "", None); v.confirm(); v.jump(datetime.combine(v.today, at(9, 29)))
    out = web.run({"do": "/api/order", "q": {"symbol": "NIFTY CE", "side": "buy"}, "state": v.token()}, "1.1.1.1")
    assert out["refused"] and out["view"]["ringing"] and out["view"]["state"] == "locked"


@pytest.mark.parametrize("bad", ["0", "2.5", "abc", "-1", "999"])
def test_a_strange_number_of_losses_is_explained(bad):
    with pytest.raises(ValueError, match="poore number"):
        web.run({"do": "/api/promise", "text": "x", "q": {"losses": bad, "plain": "1"}}, "1.1.1.1")


def test_a_limit_by_hand_needs_no_sarvam(monkeypatch):
    monkeypatch.setenv("SARVAM_API_KEY", "k"); monkeypatch.setattr(sarvam, "_post", lambda *a, **k: 1 / 0)
    out = web.run({"do": "/api/promise", "live": True, "text": "Agar 3 loss hue", "q": {"losses": "3", "plain": "1"}}, "1.1.1.1")
    assert out["result"]["rules"]["max_losses"] == "3" and "work" not in out


def test_old_style_addresses_are_not_all_one_visitor():
    assert web.address("::ffff:1.2.3.4") == "1.2.3.4"
