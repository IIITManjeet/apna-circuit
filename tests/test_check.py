"""Check before you pay: rules first, real words only, never "safe"."""
import base64
import json
import re
import subprocess
import sys
import time
from pathlib import Path

import pytest

from apna_circuit import check, people, sarvam, web

HERE = Path(check.__file__).parent


@pytest.mark.parametrize("text,signs", [
    ("Join our VIP Telegram group. Guaranteed 5% daily profit. Only 3 seats left", {"group", "sure", "hurry"}),
    ("Withdraw karne ke liye pehle 18% tax jama karein", {"unlock"}),
    ("Your account is blocked, share OTP to continue", {"secret"}),
    ("Open an institutional account with our FII desk", {"institution"}),
    ("We will recover your F&O losses in 10 days", {"recover"}),
    ("Install the app from this link https://x.example/app.apk", {"app"}),
    ("मेरे पैसे दोगुना करने का वादा किया है", {"sure"}),
    ("Don't miss guaranteed returns", {"sure"}),
])
def test_known_signs_are_found_without_ai(text, signs):
    assert signs <= {s["sign"] for s in check.look(text, False)["signs"]}


@pytest.mark.parametrize("text", ["Never share your OTP or PIN with anyone. HDFC Bank", "Your OTP is 449201. Do not share it with anyone.",
                                  "NIFTY closed at 25,180 today.", "There is no guarantee of returns.", "Do not join any Telegram group."])
def test_ordinary_messages_and_warnings_are_not_flagged(text):
    d = check.look(text, False)
    assert not d["signs"] and d["level"] == "unsure"            # rules alone never say "nothing found"


def prism(kind="talk", scam=.1, paid=.1, at=0, **high):
    """A pretend Prism: every sign is unlikely unless named."""
    calls = []
    def judge(text, questions):
        calls.append((text, questions))
        if questions is not check.QUESTIONS:
            return {k: {"choice": str(at)} for k in questions}
        return {**{k: {"noul": high.get(k, .05)} for k in check.SIGNS}, "kind": {"choice": kind}, "scam": {"noul": scam}, "paid": {"noul": paid}}
    judge.calls = calls
    return judge


@pytest.fixture(autouse=True)
def forget():
    check.KEPT.map.clear()


def test_prism_adds_signs_and_the_quote_is_a_real_sentence(monkeypatch):
    monkeypatch.setattr(check, "judge", j := prism(recover=.95, at=1))
    d = check.look("Namaste ji. Doobe paise hum nikalwa denge. Phone 9876543210, UPI a.b@okicici", True)
    assert [{k: x[k] for k in ("sign", "words")} for x in d["signs"]] == [{"sign": "recover", "words": "Doobe paise hum nikalwa denge."}] and d["level"] == "stop" and d["ai"]
    sent = json.dumps(j.calls)
    assert "9876543210" not in sent and "a.b@" not in sent                                 # numbers and names are covered


def test_rules_need_a_little_agreement_from_prism(monkeypatch):
    monkeypatch.setattr(check, "judge", prism())
    assert check.look("Kisi group mein guaranteed return mile toh woh fraud hai", True)["level"] == "none"
    check.KEPT.map.clear(); monkeypatch.setattr(check, "judge", prism(sure=.4))
    assert check.look("Guaranteed return milega", True)["level"] == "stop"


def test_the_whole_message_can_raise_the_alarm(monkeypatch):
    monkeypatch.setattr(check, "judge", prism(scam=.9))
    d = check.look("Kuch ajeeb sa message", True)
    assert d["level"] == "slow" and d["signs"] == []


def test_the_same_forward_is_paid_for_once(monkeypatch):
    monkeypatch.setattr(check, "judge", j := prism(sure=.9))
    for text in ("Paisa badhega pakka hai", "paisa  badhega PAKKA hai 🚀🚀", "Paisa badhega pakka hai"):
        assert check.look(text, True)["level"] == "stop"
    assert len(j.calls) == 1 and "Paisa" not in repr(check.KEPT.map)                        # the message itself is not kept
    check.look("Paisa nahi badhega pakka hai", True)
    assert len(j.calls) == 2                                                                 # one word more is another message


def test_rules_answer_when_sarvam_is_down(monkeypatch):
    def down(*a): raise sarvam.SarvamError("down")
    monkeypatch.setattr(check, "judge", down)
    d = check.look("Guaranteed profit", True)
    assert d["level"] == "stop" and not d["ai"] and not check.known("Guaranteed profit")    # a failure is not remembered


def test_recorded_replies_still_pass():
    out = subprocess.run([sys.executable, "tools/bench_check.py"], capture_output=True, text=True, cwd=HERE.parent).stdout
    assert re.search(r"Final set.*caught 30/30.*flagged 3/20", out)


# ---- who may use Sarvam
def ask(token="", text="Aaj ka message", **more):
    return web.run({"do": "/api/check", "text": text, **more}, "9.9.9.9", "", token)["result"]


@pytest.fixture
def signed(monkeypatch):
    monkeypatch.setenv("SARVAM_API_KEY", "k"); monkeypatch.setenv("SUPABASE_URL", "https://abc.supabase.co"); monkeypatch.setenv("SUPABASE_KEY", "sb_publishable_x")
    monkeypatch.setattr(check, "judge", j := prism(sure=.9)); monkeypatch.setattr(web, "METER", web.Meter()); monkeypatch.setattr(web, "GUESTS", web.Meter(3, 300, 86400))
    left = {"a.b.c": 1}
    def post(url, headers, **k):
        token = headers["Authorization"].removeprefix("Bearer ")
        ok = token in left
        if ok: left[token] = max(-1, left[token] - 1)
        return type("R", (), {"ok": ok, "json": lambda self: left[token]})()
    monkeypatch.setattr(people.requests, "post", post)
    return j


def test_three_free_checks_then_sign_in(signed):
    for i in range(3):
        assert ask(text=f"Message {i}")["ai"]
    assert len(signed.calls) == 3
    d = ask(text="Message 4")
    assert d["need"] == "signin" and d["level"] == "unsure" and len(signed.calls) == 3
    assert ask(text="Message 1")["ai"] and len(signed.calls) == 3                               # judged already: free for everyone
    assert web.run({"do": "/api/check", "text": "Kisi aur ka"}, "7.7.7.7")["result"]["ai"]       # someone else still has theirs


def test_signed_in_people_use_their_own_turns(signed):
    assert ask("a.b.c")["ai"] and len(signed.calls) == 1
    assert ask("a.b.c", "Kal ka message")["need"] == "tomorrow" and len(signed.calls) == 1     # turns used up


def test_when_sign_in_is_asleep_they_are_a_guest_not_worse(signed, monkeypatch):
    monkeypatch.setattr(web, "GUESTS", web.Meter(1, 300, 86400))
    assert ask("x.y.z", "pehla")["ai"]
    assert ask("x.y.z", "doosra")["need"]


def test_free_checks_have_a_ceiling_and_can_be_turned_off(signed, monkeypatch):
    monkeypatch.setattr(web, "GUESTS", web.Meter(3, 2, 86400))
    got = [web.run({"do": "/api/check", "text": f"m{i}"}, f"1.1.1.{i}")["result"]["ai"] for i in range(3)]
    assert got == [True, True, False]
    monkeypatch.setenv("LIVE", "off")
    assert not web.run({"do": "/api/check", "text": "naya"}, "2.2.2.2")["result"]["ai"]


def test_voice_needs_sign_in_too(signed):
    with pytest.raises(ValueError, match="sign in"):
        web.run({"do": "/api/check", "audio": "AAAA"}, "9.9.9.9")


def test_secret_keys_never_reach_the_browser(monkeypatch):
    monkeypatch.setenv("SUPABASE_URL", "https://abc.supabase.co")
    secret = "x." + base64.urlsafe_b64encode(b'{"role":"service_role"}').decode().rstrip("=") + ".y"
    for bad in ("", "sb_secret_abc", secret):
        monkeypatch.setenv("SUPABASE_KEY", bad)
        assert people.setup() is None
    monkeypatch.setenv("SUPABASE_KEY", "sb_publishable_x"); monkeypatch.setenv("SUPABASE_URL", "https://evil.example")
    assert people.setup() is None


def test_upi_paid_and_distress():
    d = check.look("maine 50000 bhej diye a.b@okaxis par, brokerx.brk@validhdfc, help@site.in. mar jaana chahta hoon", False)
    assert d["paid"] and d["care"] and d["upi"] == [{"id": "a.b@okaxis", "valid": False}, {"id": "brokerx.brk@validhdfc", "valid": True}]


def test_odd_text_is_fast():
    start = time.time()
    for bad in ("withdraw!" * 220, "pay " * 500, "sebi.,.,.," * 200, "a@" * 1000, "1 -" * 660, "भेज " * 500):
        check.look(bad, False)
    assert time.time() - start < 2


def test_it_works_through_the_server_and_never_says_safe(monkeypatch):
    monkeypatch.delenv("SARVAM_API_KEY", raising=False)
    long = "x " * 700 + "guaranteed profit"
    assert web.run({"do": "/api/check", "text": long}, "8.8.8.8")["result"]["level"] == "stop"
    js = (HERE / "static" / "check.js").read_text("utf-8")
    assert set(re.findall(r"^  (\w+): \{ t: ", js, re.M)) == set(check.SIGNS) | {"stop", "slow", "none", "unsure"}      # each sign has its words
    assert not re.search(r"(is|looks|seems) safe|safe hai'|safe lagta", js.replace("yeh nahi ki yeh safe hai", ""))


@pytest.mark.parametrize("text,paid", [("I have not paid anything yet", False), ("I never paid them", False), ("maine paisa nahi bheja", False), ("I paid them 5000 yesterday", True), ("maine 5000 bhej diye", True), ("paisa bhej diya hai maine", True)])
def test_already_paid_is_not_guessed_from_a_no(text, paid):
    assert check.look(text, False)["paid"] is paid


def test_a_pan_is_covered():
    assert check.hidden("mera PAN ABCDE1234F hai") == "mera PAN xxxxxxxxxx hai"
