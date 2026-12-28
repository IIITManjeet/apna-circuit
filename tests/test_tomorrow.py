"""A line for the next morning, what the money is for, a limit that moved further away, and trades rushed into after a loss."""
from datetime import datetime, timedelta
from decimal import Decimal
from pathlib import Path

from apna_circuit import limit
from apna_circuit.engine import Book, Trade
from test_in_browser import browser, note_loss, page, record_and_seal      # noqa: F401


def book(*trades):
    """(minute opened, minute closed, rupees)"""
    at = datetime(2026, 12, 14, 10)
    return Book([Trade("X", at + timedelta(minutes=a), at + timedelta(minutes=b), Decimal(p)) for a, b, p in trades])


def test_a_rushed_trade_starts_soon_after_a_loss():
    got = limit.hurry(book((0, 5, -100), (20, 25, -200), (41, 45, 50), (46, 50, 70)))
    assert got == {"lost": 2, "fast": 1, "fast_sum": -200, "fast_lost": 1, "rest": 3, "rest_sum": 20}       # 15 minutes counts, 16 does not, after a win does not


def test_an_open_loss_and_another_day_do_not_count():
    a = book((0, 60, -500), (10, 20, 100))                    # opened before the loss was closed
    a.trades.append(Trade("X", datetime(2026, 12, 15, 9, 20), datetime(2026, 12, 15, 9, 30), Decimal(-5)))
    assert limit.hurry(a)["fast"] == 0


def test_the_sample_file_and_a_typed_day():
    got = limit.from_file((Path(__file__).parents[1] / "sample_trades.csv").read_text())["hurry"]
    assert got["fast_sum"] == -13875 and got["fast"] + got["rest"] == 20
    assert "hurry" not in limit.from_amounts("-900,675")      # typed amounts have no times


def close_the_day(page):
    page.click("#enough")
    if page.locator("#lockTitle").is_hidden():
        page.click("#enough")
    page.wait_for_selector("#lockedView:not([hidden])")


def test_a_line_for_the_next_morning_is_there_and_goes_when_recordings_are_deleted(page):
    page.goto("/app?real")
    record_and_seal(page, "2")
    page.wait_for_selector("#realView:not([hidden])")
    close_the_day(page)
    assert page.locator("#recLetter").is_hidden()             # one question at a time
    page.click("#didStop")
    page.click("#recLetter")
    page.wait_for_selector("#recLetter.rec")
    page.wait_for_timeout(700)
    page.click("#recLetter")
    page.wait_for_selector("#tryLetter:visible")
    mine = page.evaluate("localStorage.letter")
    # the next day: every page clears what belongs to one day, and this line stays
    page.evaluate("for (const k of Object.keys(localStorage)) if (k.startsWith('real:')) delete localStorage[k]")
    page.reload()
    page.wait_for_selector("#letterCard:visible")
    page.click("#hearLetter")
    page.wait_for_function("x => heard.includes(x)", arg=mine)
    page.evaluate("wipeVoice()")
    assert page.evaluate("localStorage.letter") is None and page.locator("#letterCard").is_hidden()


def test_a_limit_that_moved_further_away_is_said_once_before_the_seal(page):
    page.goto("/app?real")
    page.evaluate("localStorage.lastLimit = JSON.stringify({day: '2026-01-01', rules: {max_losses: 2}})")
    page.reload()
    page.wait_for_selector("#demoGo:visible")
    for losses, said in (("2", False), ("4", True)):
        page.fill("#losses", losses)
        page.click("#demoGo")
        page.wait_for_selector("#confirm:not([hidden])")
        assert page.locator("#looser").is_visible() is said
        if not said:
            page.click("#again")
    page.click("#yes")
    page.wait_for_selector("#realView:not([hidden])")
    page.wait_for_function("JSON.parse(localStorage.lastLimit).rules.max_losses == 4")


def test_one_more_loss_next_to_what_the_money_is_for(page):
    page.goto("/app?real")
    page.evaluate("localStorage.goal = JSON.stringify({name: 'Diya ki fees', rs: 10000})")
    page.reload()
    record_and_seal(page, "3")
    page.wait_for_selector("#realView:not([hidden])")
    assert page.evaluate("goalLine()") == ""                  # no loss yet, so nothing to say
    note_loss(page, "900")
    page.wait_for_function("st.trades?.length === 1")
    assert "9%" in page.evaluate("goalLine()") and "₹900" in page.evaluate("goalLine()")


def test_the_answer_about_the_brokers_stop_can_be_changed(page):
    page.goto("/app?real")
    record_and_seal(page, "2")
    page.wait_for_selector("#stopCard:visible")
    page.select_option("#stopWho", "zerodha")
    page.click("#stopYes")
    assert page.evaluate("localStorage['real:brokerStop']") == "each"      # never "set": there is no such stop
    page.click("#stopAgain")
    page.select_option("#stopWho", "dhan")
    page.click("#stopYes")
    page.wait_for_timeout(1300)
    assert page.locator("#stopCard").is_hidden() and page.evaluate("localStorage['real:brokerStop']") == "yes"


def test_words_typed_while_the_mic_is_on_are_the_ones_that_count(page):
    sent = []
    page.route("**/api/do", lambda r: (sent.append(r.request.post_data_json), r.continue_())[1])
    page.goto("/check")
    page.click("#mic")
    page.wait_for_selector("#mic.rec")
    page.fill("#text", "Send 5000 rupees now to get your prize")
    page.click("#go")
    page.wait_for_selector("#mic:not(.rec)")
    page.wait_for_timeout(1500)
    assert [("audio" in x) for x in sent if x and x.get("do") == "/api/check"] == [False]


def test_one_recording_at_a_time_and_the_voice_from_home_is_kept_at_the_seal(page):
    page.goto("/app?real")
    page.fill("#losses", "2")
    page.click("#demoGo")
    page.wait_for_selector("#confirm:not([hidden])")
    page.evaluate("extras.open = homeRow.open = true")
    page.click("#recHome")
    page.wait_for_selector("#recHome.rec")
    page.wait_for_timeout(900)
    page.click("#yes")                                        # they are still speaking
    page.wait_for_selector("#realView:not([hidden])")
    assert page.evaluate("!!localStorage['real:home']")
    page.evaluate("typeTrade.open = false; sayTrade.click()")
    page.wait_for_selector("#sayTrade.rec")
    page.click("#sayWhy")
    page.wait_for_selector("#sayWhy.rec")
    assert page.locator("button.rec").count() == 1


def test_trades_that_open_and_close_at_the_same_moment_do_not_rush_each_other():
    assert limit.hurry(book((5, 5, -10), (5, 5, -20)))["fast"] == 0


def test_a_limit_that_was_dropped_is_said_too(page):
    page.goto("/app?real")
    page.evaluate("localStorage.lastLimit = JSON.stringify({day: '2026-01-01', rules: {max_losses: 2, max_daily_loss: '2000', stop_time: '11:00:00'}})")
    say = lambda r: page.evaluate("r => looser(r)", r)
    assert "₹2,000" in say({"max_losses": 2, "stop_time": "11:00:00"})
    assert say({"max_losses": 2, "max_daily_loss": "2000", "stop_time": "11:00:00"}) == "" and say({"max_losses": 1, "max_daily_loss": 500, "stop_time": "10:00"}) == ""
    assert "₹5,000" in say({"max_losses": 2, "max_daily_loss": 5000, "stop_time": "11:00:00"}) and "14:00" in say({"max_losses": 2, "max_daily_loss": 2000, "stop_time": "14:00"})
    assert "nahi hai" in say({"max_losses": 2, "max_daily_loss": 2000})


def test_the_main_button_stays_on_the_first_screen_with_a_line_from_last_time(page):
    page.goto("/app?real")
    page.evaluate("localStorage.letter = 'data:audio/wav;base64,UklGRg=='; localStorage.notes = JSON.stringify([{text: 'took a double lot after a loss', kind: 'chase', at: 1}])")
    page.reload()
    page.wait_for_selector("#letterCard:visible")
    page.wait_for_timeout(500)
    b = page.locator("#recPromise").bounding_box()
    assert b["y"] + b["height"] < page.locator("nav.pages").bounding_box()["y"]


def test_deleting_recordings_while_one_is_made_leaves_nothing(page):
    page.goto("/app?real")
    record_and_seal(page, "2")
    page.wait_for_selector("#realView:not([hidden])")
    close_the_day(page)
    page.click("#didStop")
    page.click("#recLetter")
    page.wait_for_selector("#recLetter.rec")
    page.wait_for_timeout(600)
    page.evaluate("wipeVoice()")
    page.wait_for_timeout(700)
    assert page.evaluate("localStorage.letter") is None and page.locator("button.rec").count() == 0
