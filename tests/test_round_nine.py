"""What nine independent testers and one real Sarvam run found on the evening of 28 December, kept fixed."""
import json
from datetime import datetime
from decimal import Decimal

import pytest

from apna_circuit import brokers, check, talk, told, web
from apna_circuit.brokers import Fill, closed


def fill(order, id, at, side, qty, price, name="A"):
    return Fill(order, id, f"2026-12-28T{at}", name, (name,), side, Decimal(qty), Decimal(price))


# ---- brokers
def test_parts_of_one_order_in_another_sequence_are_still_one_trade():
    buy, a, b = fill("1", "91", "10:00:00", "BUY", 65, 100), fill("2", "92", "10:05:00", "SELL", 30, 90), fill("2", "93", "10:05:00", "SELL", 35, 90)
    one, two = closed([buy, a, b])[0], closed([buy, b, a])[0]
    assert one == two and one[0]["result"] == -650


def test_a_part_that_arrives_late_is_not_a_second_trade():
    first = closed([fill("1", "91", "10:00:00", "BUY", 30, 100), fill("2", "92", "10:05:00", "SELL", 30, 90)])[0]
    whole = closed([fill("1", "91", "10:00:00", "BUY", 30, 100), fill("1", "94", "10:00:00", "BUY", 35, 100), fill("2", "92", "10:05:00", "SELL", 30, 90), fill("2", "93", "10:05:00", "SELL", 35, 90)])[0]
    assert [t["id"] for t in first] == [t["id"] for t in whole]


def test_a_reversal_is_two_trades_with_two_names():
    done = closed([fill("1", "1", "10:00:00", "BUY", 65, 100), fill("2", "2", "10:01:00", "SELL", 130, 90), fill("3", "3", "10:02:00", "BUY", 65, 95)])[0]
    assert [t["result"] for t in done] == [-650, -325] and done[0]["id"] != done[1]["id"]


def test_a_trade_without_an_order_number_is_trouble_and_not_a_calm_day(monkeypatch):
    b = brokers.ALL["dhan"]
    monkeypatch.setattr(b, "kept", None); monkeypatch.setattr(b, "call", lambda *a, **k: [{b.order_field: None}])
    with pytest.raises(brokers.BrokerError):
        b.book(["1"])
    b.kept = None


@pytest.fixture
def dummy(monkeypatch):
    """A dummy-broker day whose clock and trades the test moves."""
    class Clock(datetime):
        at = datetime.now().replace(hour=10, minute=0, second=0, microsecond=0)
        @classmethod
        def now(cls, tz=None): return cls.at
    monkeypatch.setattr(web, "datetime", Clock); monkeypatch.setenv("LIVE", "off")
    book = []
    monkeypatch.setattr(type(brokers.ALL["dummy"]), "given", lambda self, sent: list(book))
    box = {"state": None}
    def go(do, text="", **q):
        r = web.run({"do": do, "real": True, "broker": "dummy", "state": box["state"], "text": text, "q": {k: str(v) for k, v in q.items()}}, "9.9.9.9"); box["state"] = r["state"]; return r["view"]
    def trade(n, at, result):
        day = Clock.at.date().isoformat()
        for i, (side, price) in enumerate((("BUY", 1000), ("SELL", 1000 + result))):
            book.append(Fill(str(2 * n + i), "1", f"{day}T{at}", "X", ("X",), side, Decimal(1), Decimal(price)))
    go.clock, go.trade, go.book = Clock, trade, book
    return go


def test_trades_made_in_the_background_count_even_after_the_stop_time(dummy, monkeypatch):
    real = web.Visit.confirm
    def eleven(self):
        self.pending = (web.from_json({"stop_time": "11:00"}), *self.pending[1:]); real(self)
    monkeypatch.setattr(web.Visit, "confirm", eleven)
    dummy("/api/promise", "11 baje ke baad band, kyunki ghar", plain=1, why="ghar"); dummy("/api/confirm")
    for n in range(3): dummy.trade(n, f"10:{10 + n}:00", -500)
    dummy.trade(3, "11:05:00", -200)
    dummy.clock.at = dummy.clock.at.replace(hour=11, minute=20)
    v = dummy("/api/sync")
    assert v["state"] == "locked" and v["hisaab"]["losses"] == 3 and int(v["hisaab"]["result"]) == -1500
    assert (v["broker"]["late"], v["broker"]["late_sum"]) == (1, -200)


def test_trades_after_the_limit_are_said(dummy):
    dummy("/api/promise", "Agar 1 loss hue, kyunki ghar", plain=1, losses=1, why="ghar"); dummy("/api/confirm")
    dummy.trade(0, "10:01:00", -500); assert dummy("/api/sync")["state"] == "locked"
    dummy.trade(1, "10:05:00", -700); dummy.trade(2, "10:06:00", 100)
    v = dummy("/api/sync")
    assert v["hisaab"]["losses"] == 1 and (v["broker"]["late"], v["broker"]["late_sum"]) == (2, -600)
    assert dummy("/api/sync")["broker"]["late"] == 2


# ---- scam check
def prism(kind="talk", d=.05, **over):
    def judge(text, questions):
        if "kind" not in questions: return {k: {"choice": "0"} for k in questions}
        return {k: {"choice": kind} if k == "kind" else {"noul": over.get(k, d)} for k in questions}
    return judge


def look(monkeypatch, text, **k):
    monkeypatch.setattr(check, "KEPT", type(check.KEPT)("t")); monkeypatch.setattr(check, "judge", prism(**k))
    return check.look(text, True)


def test_fear_is_a_sign_of_its_own(monkeypatch):
    d = look(monkeypatch, "आपका पार्सल ड्रग्स के साथ पकड़ा गया है। वीडियो कॉल पर रहें और किसी को न बताएं", threat=.95)
    assert d["level"] == "stop" and [s["sign"] for s in d["signs"]] == ["hurry"]


@pytest.mark.parametrize("text, sign", [("Sir enter your UPI PIN to receive 12,000 cashback.", "secret"), ("Deposit 18% tax to withdraw your profit.", "unlock")])
def test_one_calm_answer_does_not_take_a_costly_sign_away(monkeypatch, text, sign):
    assert sign in [s["sign"] for s in look(monkeypatch, text)["signs"]]


@pytest.mark.parametrize("text", ["SEBI warns investors: do not deal with unregistered entities promising guaranteed returns.", "SBI: do not tell anyone your OTP.", "Aaj no loss, 500 ka profit hua"])
def test_a_real_warning_is_not_called_fraud_by_the_rules(text):
    assert not check.rules(text)


@pytest.mark.parametrize("text", ["I transferred 20k to him, now he is not picking up", "mere account se 40,000 kat gaye", "मेरे खाते से 40,000 कट गए", "I got scammed of 30000", "paisa bhej chuka hoon, ab kya karun"])
def test_money_already_gone_is_understood(text):
    assert check.has_paid(text)


@pytest.mark.parametrize("text", ["Agar maine 10,000 bhej diye toh kya hoga", "Your account has been debited by 500", "Maine paisa nahi bheja"])
def test_money_not_gone_is_not_an_alarm(text):
    assert not check.has_paid(text)


@pytest.mark.parametrize("text, kept", [("987 654 3210", "987"), ("rohit.k@gmail.com", "rohit"), ("482913 is my OTP", "4829"), ("account number is 50100234567890", "50100"), ("ABCDE 1234 F", "ABCDE"), ("९८७६५४३२१०", "९८७")])
def test_more_private_details_stay_on_the_device(text, kept):
    assert kept not in check.personal(text) and len(check.personal(text)) == len(text)


def test_three_losses_are_not_taken_for_a_card_number():
    assert check.personal("1200 2500 1800 ka loss") == "1200 2500 1800 ka loss" and "2345" not in check.personal("mera aadhaar 2345 6789 1234")


# ---- distress, amounts, a wrong key
@pytest.mark.parametrize("text", ["neend ki goli kha lunga", "train ke neeche aa jaunga", "my brother says he wants to die", "I want to disappear forever", "நான் சாக விரும்புகிறேன்"])
def test_plainer_words_of_despair_bring_the_helpline(text):
    assert talk.is_distress(text)


@pytest.mark.parametrize("text", ["I am not suicidal, just annoyed", "can't live without trading haha", "mar gaya aaj", "train ke time par trade kiya"])
def test_ordinary_moaning_does_not(text):
    assert not talk.is_distress(text)


def test_a_plain_list_of_results_is_read_without_sarvam():
    assert told.guess("600 lost, then 900 profit, then 1,200 lost, then 2,500 lost") == ([-600, 900, -1200, -2500], 0, "")
    assert told.guess("500 loss, 24500 CE")[0] == [] and told.guess("lost 500 and 700")[0] == []


def test_a_wrong_key_on_your_own_computer_goes_on_without_sarvam(monkeypatch):
    from apna_circuit import app
    monkeypatch.setenv("SARVAM_API_KEY", "wrong"); monkeypatch.setattr(app, "REFUSED", [])
    assert app.live()
    app.REFUSED.append(403)
    assert not app.live()
    app.REFUSED.clear(); monkeypatch.setenv("LIVE", "off")
    assert not app.live()


# ---- things going wrong
HEAD = "symbol,trade_type,quantity,price,order_execution_time\n"


@pytest.mark.parametrize("bad", ["9e999999", "1e9", "NaN", "-5", "1" * 40])
def test_a_giant_number_in_a_file_cannot_hold_up_the_server(bad):
    from apna_circuit import limit
    with pytest.raises(ValueError):
        limit.from_file(HEAD + f"A,buy,1,{bad},2026-12-01T09:20:00\nA,sell,1,100,2026-12-01T09:30:00\n")


def test_a_tradebook_saved_again_in_excel_is_read():
    from apna_circuit import limit
    r = limit.from_file(HEAD + "A,buy,10,100,05-01-2026 09:20\nA,sell,10,90,05-01-2026 09:30\n,,,,\n")
    assert r["trades"] == 1 and r["by"][1]["days"][0]["day"] == "2026-01-05" and r["by"][1]["all"] == -100


def test_when_sarvam_is_down_the_limit_page_does_not_blame_the_words(monkeypatch):
    from apna_circuit import app, limit
    from apna_circuit.sarvam import SarvamError
    def down(*a, **k): raise SarvamError("down")
    monkeypatch.setattr(told, "_ask", down); monkeypatch.setattr(told, "judge", down)
    with pytest.raises(ValueError, match="-600"):
        limit.from_words("subah do baar nuksaan hua hazaar aur paanch sau", True, app.with_key)
    assert limit.from_words("600 lost, then 900 profit, then 1,200 lost", True, app.with_key)["amounts"] == [-600, 900, -1200]


def test_refused_turns_do_not_use_up_the_day(monkeypatch):
    daily, hourly = web.Meter(160, 10**9, 86400), web.Meter(2, 400)
    monkeypatch.setattr(web, "DAILY", daily); monkeypatch.setattr(web, "METER", hourly); monkeypatch.setenv("SARVAM_API_KEY", "k")
    for _ in range(10): web.Visit(None, "7.7.7.7").spend()
    assert len(daily.seen["7.7.7.7"]) == 2


def test_a_relative_with_a_new_number_who_needs_money_means_wait(monkeypatch):
    d = look(monkeypatch, "Hi Mummy, my phone broke, this is my new number. Please send 25,000 urgently")
    assert d["level"] == "slow" and d["signs"][0]["sign"] == "person"
    assert look(monkeypatch, "Mummy ko 2000 bhej dena please, dawai leni hai.")["level"] == "none"
    assert look(monkeypatch, "This is my new number, call me when free")["level"] == "none"


# ---- putting an earlier entry right
@pytest.fixture
def real(monkeypatch):
    monkeypatch.setenv("LIVE", "off")
    box = {"state": None}
    def go(do, text="", **q):
        r = web.run({"do": do, "real": True, "state": box["state"], "text": text, "q": {k: str(v) for k, v in q.items()}}, "9.9.9.9"); box["state"] = r["state"]; return r
    go("/api/promise", "Agar 3 loss hue, kyunki ghar", plain=1, losses=3, why="ghar"); go("/api/confirm")
    return go


def results(r):
    return [t["result"] for t in r["view"]["trades"]][::-1]


def test_an_earlier_entry_can_be_put_right_without_losing_the_later_ones(real):
    for x in ("-20000", "500", "-300"): real("/api/trade", result=x)
    r = real("/api/undo", which=2, to=-2000)
    assert results(r) == [-2000, 500, -300] and int(r["view"]["hisaab"]["result"]) == -1800 and r["view"]["hisaab"]["losses"] == 2
    r = real("/api/undo", which=1)
    assert results(r) == [-2000, -300] and r["view"]["hisaab"]["trades"] == 2
    assert "badal chuke" in real("/api/undo", which=0)["refused"] and results(real("/api/state")) == [-2000, -300]
    assert results(real("/api/trade", result="-100"))[-1] == -100 and real("/api/state")["view"]["state"] == "locked"


def test_a_correction_that_reaches_the_limit_closes_the_day(real):
    for x in ("-100", "-200", "500"): real("/api/trade", result=x)
    v = real("/api/undo", which=0, to=-500)["view"]
    assert v["state"] == "locked" and v["ringing"] and v["hisaab"]["losses"] == 3


@pytest.mark.parametrize("q", [{"which": 5}, {"which": "x"}, {"which": -1}, {"which": 0, "to": "abc"}, {"which": 0, "to": "1e5"}])
def test_a_strange_correction_changes_nothing(real, q):
    real("/api/trade", result="-100")
    with pytest.raises(ValueError):
        real("/api/undo", **q)
    assert results(real("/api/state")) == [-100]


# ---- round eleven: four more testers, on the fixes themselves
@pytest.mark.parametrize("text", ["Kisi ko mat batana, OTP bhejo", "Do not tell anyone, send me the OTP now", "RBI warns your account will be blocked today, share your OTP immediately",
                                  "Police warns you are under digital arrest, transfer money to safe account", "SEBI warns this is your last chance, pay the tax to withdraw your profit"])
def test_a_scam_dressed_as_a_warning_is_still_found(text):
    assert check.look(text, False)["level"] in ("slow", "stop")


@pytest.mark.parametrize("text", ["Hi, my new number is 9876543210, please send me your address", "Papa yeh mera naya number hai 9876543210, photo bhej dena", "CBI officer arrested in 500 crore bank fraud case",
                                  "In case of an accident call the police on 112", "Aaj shaam 5000 ka ration laana, road blocked hai", "SBI: do not tell anyone your OTP."])
def test_everyday_messages_are_not_called_fraud(monkeypatch, text):
    assert not check.look(text, False)["signs"] and look(monkeypatch, text)["level"] == "none"


@pytest.mark.parametrize("text", ["700 800 1200 ka loss", "600-900-1500 loss", "75000 12000 ka loss", "1200 1500 1800 minus"])
def test_amounts_in_a_row_are_not_taken_for_a_phone_number(text):
    assert check.personal(text) == text


def test_a_phone_number_beside_a_loss_is_still_hidden():
    assert "98765" not in check.personal("500 loss hua, 98765 43210 par call karo") and "987" not in check.personal("call me on 987 654 3210, 500 ka loss")


def test_a_long_row_of_digits_is_checked_quickly():
    import time
    t = time.time(); check.look("9" * 2000, False)
    assert time.time() - t < 1.5


@pytest.mark.parametrize("text", ["I was never suicidal until today", "never suicidal before but now I am"])
def test_a_denial_about_the_past_is_not_a_denial_about_now(text):
    assert talk.is_distress(text)


def test_despair_is_answered_before_any_model_is_asked(monkeypatch):
    from apna_circuit import before
    def never(*a, **k): raise AssertionError("a model was asked first")
    monkeypatch.setattr(before, "judge", never)
    assert told.take("I want to end my life", True, never)["care"] and before.take("I want to end my life", True)["care"]


def test_yesterdays_loss_is_not_counted_without_sarvam():
    assert told.guess("kal 500 loss, aaj 700 fayda")[0] == [] and told.guess("500 loss, limit 2000 loss")[0] == []


def test_a_correction_that_reaches_the_limit_is_not_trading_past_it(real):
    for x in ("500", "-300", "-200", "200"): real("/api/trade", result=x)
    v = real("/api/undo", which=3, to=-500)["view"]
    assert v["state"] == "locked" and v["fixed"]


def test_a_part_that_comes_late_puts_the_result_right(dummy):
    dummy("/api/promise", "Agar 3 loss hue, kyunki ghar", plain=1, losses=3, why="ghar"); dummy("/api/confirm")
    day = dummy.clock.at.date().isoformat(); f = lambda o, i, at, side, q, p: Fill(o, i, f"{day}T{at}", "X", ("X",), side, Decimal(q), Decimal(p))
    dummy.book[:] = [f("1", "1", "10:00:00", "BUY", 65, 100), f("2", "2", "10:01:00", "SELL", 65, 90)]
    assert int(dummy("/api/sync")["hisaab"]["result"]) == -650
    dummy.book[:] = [f("1", "1", "10:00:00", "BUY", 65, 100), f("1", "9", "10:00:00", "BUY", 65, 100), f("2", "2", "10:01:00", "SELL", 65, 90), f("3", "3", "10:05:00", "SELL", 65, 50)]
    v = dummy("/api/sync")
    assert int(v["hisaab"]["result"]) == -3900 and v["hisaab"]["losses"] == 1


def test_a_change_names_its_entry_and_is_refused_if_the_list_moved(monkeypatch):
    monkeypatch.setenv("LIVE", "off"); box = {"state": None}
    def go(do, text="", **q):
        r = web.run({"do": do, "real": True, "state": box["state"], "text": text, "q": {k: str(v) for k, v in q.items()}}, "9.9.9.9"); box["state"] = r["state"]; return r
    go("/api/promise", "Agar 9 loss hue, kyunki ghar", plain=1, losses=9, why="ghar"); go("/api/confirm")
    for x in ("-100", "5000", "-300", "-999"): go("/api/trade", result=x)
    r = go("/api/undo", nth=1, was=5000, to=500)
    assert results(r) == [-100, 500, -300, -999] and r["view"]["changes"] == 1
    r = go("/api/undo", nth=1, was=5000)
    assert "List badal" in r["refused"] and results(r) == [-100, 500, -300, -999] and r["view"]["changes"] == 1


def test_several_written_losses_never_become_a_zero(monkeypatch):
    item = lambda *a: json.dumps({"trades": [{"outcome": "even" if not x else "loss", "rupees": abs(x) or None} for x in a], "gist": ""})
    line, answers = "1200 2500 1800 ka loss", [item(0), item(-1200, -2500, -1800)]
    monkeypatch.setattr(told, "_ask", lambda *a, **k: answers.pop(0))
    assert told.find(line)[0] == [-1200, -2500, -1800]
    answers[:] = [item(0), item(0)]
    assert told.find(line)[:2] == ([], 1)


def test_losses_said_together_are_not_added_up():
    one = lambda n: json.dumps({"trades": [{"outcome": "loss", "rupees": n}], "gist": ""})
    assert told.results(one(2100), "500, 700 aur 900 ka nuksaan")[0] == [-500, -700, -900]
    assert told.results(one(900), "do trade, kul 900 ka loss")[0] == [-450, -450]
    assert told.results(one(2100), "500, 700 aur 900, total 2100 ka loss")[0] == [-2100]
