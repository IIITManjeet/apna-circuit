"""What independent testers found on 28 December, kept fixed."""
import threading

import pytest

from apna_circuit import before, check, connector, sarvam, talk, web
from apna_circuit.sarvam import SarvamError


def test_a_verdict_stands_when_only_the_sentence_lookup_fails(monkeypatch):
    def judge(text, questions):
        if "scam" not in questions:
            raise SarvamError("ReadTimeout")
        return {k: {"noul": .95 if k in ("sure", "handover", "scam") else .03, "choice": "0"} for k in questions}
    monkeypatch.setattr(check, "judge", judge)
    d = check.look("Namaste. Our desk grows your savings each week. Let us operate things on your behalf. 7a", True)
    assert d["ai"] and d["level"] == "stop" and {s["sign"] for s in d["signs"]} >= {"sure", "handover"}


def test_the_live_talk_limit_holds_for_many_at_once_and_a_failed_start_is_given_back():
    m, got = web.Meter(2, 40), []
    many = [threading.Thread(target=lambda: got.append(m.allow("a"))) for _ in range(30)]
    [x.start() for x in many]; [x.join() for x in many]
    assert sum(got) == 2 and not m.allow("a")
    m.back("a")
    assert m.allow("a") and m.total == 2


def test_a_long_screenshot_keeps_its_end_and_says_that_it_was_cut(monkeypatch):
    end = "To withdraw, first deposit 18% tax to star.trade@okbank and send your OTP."
    monkeypatch.setattr(web, "read_picture", lambda b: "All is fine here today. " * 120 + end)
    monkeypatch.setattr(web.app, "live", lambda: True); monkeypatch.delenv("LIVE", raising=False)
    monkeypatch.setattr(web.people, "take_turn", lambda t: None)
    monkeypatch.setattr(check, "judge", lambda *a: (_ for _ in ()).throw(SarvamError("off")))
    r = web.check_message({"image": "/9j/"}, "", "x7")["result"]
    assert r["cut"] and r["text"].endswith(end) and len(r["text"]) <= check.LONG and {"unlock", "secret"} <= {s["sign"] for s in r["signs"]}


@pytest.mark.parametrize("text", ["Dear customer, we have transferred Rs 5000 to your account", "We have sent you an OTP for login", "I sent you the photos of the wedding", "maine paisa nahi bheja 5000"])
def test_an_ordinary_message_does_not_say_that_the_reader_paid(text):
    assert not check.has_paid(text)


@pytest.mark.parametrize("text", ["Paisa bhej diya hai", "maine 50000 transfer kar diye hain", "I gave him 20000 by UPI", "I have not received anything. I sent 5000", "I have already paid them", "मैंने 5000 रुपये भेज दिए"])
def test_common_ways_to_say_i_paid(text):
    assert check.has_paid(text)


@pytest.mark.parametrize("text", ["मरने का मन कर रहा है", "there is no point living", "I dont see a reason to live", "everyone would be happier without me", "I feel like dying", "zindagi se thak gaya hoon", "maut aa jaye bas", "आत्म हत्या", "मौत आ जाए"])
def test_despair_is_seen_without_any_ai(text):
    assert talk.is_distress(text)


@pytest.mark.parametrize("text", ["trading se thak gaya hoon", "I want to exit everything", "market mar gaya", "no point trading today"])
def test_a_bad_market_day_is_not_despair(text):
    assert not talk.is_distress(text)


def test_yesterdays_losses_never_become_todays_limit():
    for text in ("Yesterday I took 4 losses. Today I will stop at the second one", "Kal 5 loss hue the, aaj dusre loss par band"):
        assert sarvam.plain(text, {"max_losses": 2, "stop_time": None})["max_losses"] == 2
    assert sarvam.plain("teen loss ke baad band", {"max_losses": 2, "stop_time": None})["max_losses"] == 3
    assert sarvam.plain("after half past eleven I stop, not half past two", {"max_losses": None, "stop_time": "11:30"})["stop_time"] == "11:30"


def test_the_connector_never_gives_back_half_a_number_and_says_when_ai_did_not_run(monkeypatch):
    monkeypatch.setattr(connector.app, "live", lambda: False)
    out = connector.use("check_message", "Please send the money today to withdraw all of it to my own number 98765 43210 thanks")
    assert "98765" not in str(out) and "43210" not in str(out)
    assert "plain rules" in connector.use("check_reason", "My savings are all going in, exit at 100")[1]
    assert before.take("NIFTY upar gaya toh lunga", False)["ai"] is False


@pytest.mark.parametrize("text,right", [("I will stop after 1.5 losses", 1), ("I had 4 losses yesterday, today I stop after one", 1), ("2-3 loss ke baad band", 2), ("stop after twenty five losses", 25), ("thirty two losses", 32), ("aaj ek ke baad band, paanch loss nahi", 1)])
def test_a_right_number_from_the_model_is_never_replaced_by_a_wrong_one(text, right):
    assert sarvam.plain(text, {"max_losses": right, "stop_time": None})["max_losses"] == right


def test_a_plain_number_still_wins_when_it_is_the_only_one():
    assert sarvam.plain("teen loss ya 5,000 rupaye", {"max_losses": 2, "stop_time": None})["max_losses"] == 3


def test_only_the_promise_on_the_screen_can_be_sealed(monkeypatch):
    monkeypatch.setenv("LIVE", "off")
    def go(do, state=None, **q): return web.run({"do": "/api/" + do, "q": q, "state": state, "real": True, "text": q.pop("text", "")}, "seal")
    mine = go("promise", text="do loss ke baad band", plain="1", losses="2")
    other = go("promise", mine["state"], text="nau loss ke baad band", plain="1", losses="9")
    with pytest.raises(ValueError, match="doosre tab"):
        go("confirm", other["state"], said=mine["result"]["said"][:80])
    assert go("confirm", other["state"], said=other["result"]["said"][:80])["view"]["promise"]["rules"]["max_losses"] == "9"


@pytest.mark.parametrize("text,has", [("Stop loss nahi lagaunga, seedha hold karunga", False), ("No stop loss this time", False), ("बिना स्टॉप लॉस के ले रहा हूं", False), ("I never exit in loss", False), ("24950 par nikal jaunga", True), ("stop loss 90 par hai", True)])
def test_saying_no_to_a_stop_loss_is_not_an_exit(text, has):
    assert before.take(text, False)["exit"] is has


def test_a_note_of_despair_is_marked_and_never_quoted_back():
    notes, page = open("apna_circuit/static/notes.js", encoding="utf-8").read(), open("apna_circuit/page.html", encoding="utf-8").read()
    assert "...(care && { care })" in notes and notes.count("!n.care") == 2
    assert page.count("localStorage.notes") == 2                # one in oldNotes(), one that only asks if any note can be compared


def test_half_a_reply_never_wipes_the_day():
    page = open("apna_circuit/page.html", encoding="utf-8").read()
    assert page.index("if(!d.state||!d.view)throw") < page.index("blob=d.state;")


def test_a_bank_message_is_not_i_paid_even_when_prism_says_so(monkeypatch):
    monkeypatch.setattr(check, "judge", lambda text, q: {k: {"noul": .95 if k == "paid" else .02, "choice": "0"} for k in q})
    assert not check.look("Dear customer, we have transferred Rs 5000 to your account. Ref 8836", True)["paid"]
    assert not check.look("Aapke account mein 5000 jama ho gaya hai. 8837", True)["paid"]
    assert check.look("I sent 5000 to your account but got nothing back 8838", True)["paid"]
    assert check.look("Unhone kaha tha double hoga, ab phone band hai aur sab chala gaya 8839", True)["paid"]
