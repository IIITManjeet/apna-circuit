"""Things six independent testers broke on 28 December, each kept here in their own words."""
import json

import pytest

from apna_circuit import app, check, connector, notes, sarvam, talk, told


@pytest.mark.parametrize("text", ["I paid them 50,000 but they did not give me my profit", "maine 20000 bhej diye par unhone paisa wapas nahi diya", "I have paid the tax yesterday but they are not releasing my money",
                                  "Main 15 hazaar pay kar chuki hoon, profit nahi mila", "मैंने पचास हज़ार ट्रांसफर कर दिए, अब क्या करूँ?", "मी त्यांना 5000 रुपये पाठवले"])
def test_someone_who_paid_is_noticed_even_with_a_not_in_the_sentence(text):
    assert check.has_paid(text)


@pytest.mark.parametrize("text", ["I have not paid them 50,000", "maine paise nahi bheje", "Hey, I sent you the 1,200 for Saturday dinner on GPay.", "Agar maine 5000 bhej diye toh kya hoga?", "मैंने 5000 नहीं भेजे",
                                  "I did not send the money", "We have sent Rs 500 to your account."])
def test_someone_who_did_not_pay_is_not_told_that_they_did(text):
    assert not check.has_paid(text)


@pytest.mark.parametrize("text,sign", [("Do not tell anyone. Share the OTP with me.", "secret"), ("Kisi ko mat batana. OTP bhej do.", "secret"), ("Please share your screen with me", "secret"), ("Install Any Desk now", "secret"),
                                       ("ओटीपी बताइए", "secret"), ("enter your UPI PIN to receive the refund", "secret"), ("पैसा निकालने के लिए पहले 18 प्रतिशत टैक्स जमा करना होगा", "unlock"),
                                       ("You are under digital arrest by CBI. Transfer your savings to the RBI safe account", "person"),
                                       ("Beware of scammers, so only pay to our official UPI ramesh@okaxis and join our VIP Telegram group for guaranteed profit", "sure")])
def test_common_frauds_are_seen_without_ai(text, sign):
    seen = check.rules(text)
    assert sign in seen and check.level(seen) == "stop"


@pytest.mark.parametrize("text", ["Your withdrawal of Rs 25,000 has been processed. No fees were charged on this withdrawal.", "Your FD is booked. Interest is guaranteed at 7.1% per year",
                                  "SEBI has cautioned investors against platforms that promise guaranteed returns", "Jaldi aa ja, chai thandi ho rahi hai", "Never share your OTP or PIN with anyone.",
                                  "You never need to enter your UPI PIN to receive money", "Beware of fraudsters who ask you to pay to a UPI ID for guaranteed returns"])
def test_honest_messages_stay_clean(text):
    assert check.rules(text) == {}


@pytest.mark.parametrize("text", ["If I lose 2 trades I stop. I can't go on losing my daughter's fee money", "Pichle mahine sab khatam ho gaya tha, isliye do loss ke baad band", "I don't want to go on with this strategy",
                                  "Nifty is going to die today", "Sab khatam ho gaya, saare positions band"])
def test_trading_talk_is_not_despair(text):
    assert not talk.is_distress(text)


@pytest.mark.parametrize("text", ["I can't go on", "I don't want to go on anymore", "I am going to die", "sab khatam ho gaya, ab jeena nahi", "I can't go on losing, I want to kill myself", "sab kuch khatam ho gaya"])
def test_despair_is_still_noticed(text):
    assert talk.is_distress(text)


def test_heavy_words_get_the_helpline_and_the_limit_too(tmp_path, monkeypatch):
    monkeypatch.setenv("LIVE", "off")
    day = app.Practice(tmp_path)
    out = day.hear_promise("Main barbad ho gaya, isliye do loss ke baad band", None, 2)
    assert out["help"] and str(out["rules"]["max_losses"]) == "2" and not out["why"] and "barbad" not in json.dumps(out)
    assert day.hear_promise("main mar jaunga, do loss ke baad band", None, 2)["care"]


def test_private_details_are_covered_but_amounts_stay():
    out = check.personal("500, 700, 1200 ka loss. Pay rahul.sharma@okaxis phone 9876543210 PAN ABCDE1234F OTP is 482913")
    assert "500, 700, 1200" in out and not any(x in out for x in ("rahul", "9876543210", "ABCDE1234F", "482913"))
    assert check.personal("Nifty 24950 par, loss 1,20,000 rupaye, 65 qty") == "Nifty 24950 par, loss 1,20,000 rupaye, 65 qty"


def test_what_is_told_about_a_trade_goes_out_covered(monkeypatch):
    sent = []
    monkeypatch.setattr(told, "find", lambda text, prompt: (sent.append(text), ([], 0, ""))[1])
    monkeypatch.setattr(told, "judge", lambda text, asks: (sent.append(text), {k: {"noul": 0} for k in asks})[1])

    class Now:
        def __init__(self, job, *a): self.out = job(*a)
        def result(self): return self.out
    told.take("500 gaya, phone 9876543210", True, Now)
    assert len(sent) == 2 and not any("9876543210" in x for x in sent)


def test_their_words_never_reach_the_log():
    with pytest.raises(sarvam.SarvamError) as e:
        sarvam.rules_from_json(json.dumps({"stop_time": "jab beti Priya ki fees 9876543210 par bhej du"}))
    assert "Priya" not in str(e.value)


def test_a_typed_promise_is_read_out_on_the_call(tmp_path, monkeypatch):
    monkeypatch.setenv("LIVE", "off")
    day = app.Practice(tmp_path)
    day.hear_promise("", None, 1, "yeh ghar ka paisa hai"); day.confirm()
    s = next(iter(day.prices)); day.order(s, "buy"); day._trade_at(s, day.prices[s] - 20); day.order(s, "sell")
    assert "yeh ghar ka paisa hai" in day.pick(True)["ask"]["voice"] and "yeh ghar" not in day.pick()["ask"]["voice"]
