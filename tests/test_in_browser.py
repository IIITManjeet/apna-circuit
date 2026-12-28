"""The promise of the app, in a real browser: what a person says in the morning is what plays on the call.

Needs Playwright with Chromium. Without them these tests are skipped; every pull request runs them. Sarvam is a stand-in here.
"""
import mimetypes
import threading
from http.server import ThreadingHTTPServer
from pathlib import Path

import pytest

from apna_circuit import web
from apna_circuit.web import Meter

sync = pytest.importorskip("playwright.sync_api")
PUBLIC = Path(__file__).parents[1] / "public"
PHONE = {"width": 360, "height": 740}


class Site(web.handler):
    """The published pages and the hosted API, on this computer."""
    def do_GET(self):
        name = self.path.split("?")[0].lstrip("/") or "index.html"
        page = PUBLIC / name if Path(name).suffix else PUBLIC / f"{name}.html"
        if name.startswith("api/") or not page.is_file():
            return self.send_error(404)
        data = page.read_bytes()
        self.send_response(200)
        self.send_header("Content-Type", mimetypes.guess_type(page.name)[0] or "font/woff2")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)


@pytest.fixture(scope="module")
def browser():
    with sync.sync_playwright() as p:
        try:
            b = p.chromium.launch(args=["--use-fake-ui-for-media-stream", "--use-fake-device-for-media-stream", "--autoplay-policy=no-user-gesture-required"])
        except sync.Error as e:
            pytest.skip(f"no Chromium here: {str(e)[:60]}")
        yield b
        b.close()


@pytest.fixture
def page(browser, monkeypatch):
    monkeypatch.setenv("LIVE", "off")
    for name in ("METER", "GUESTS"):
        monkeypatch.setattr(web, name, Meter(10**6, 10**6))
    server = ThreadingHTTPServer(("127.0.0.1", 0), Site)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    tab = browser.new_context(viewport=PHONE, permissions=["microphone"], base_url=f"http://127.0.0.1:{server.server_port}").new_page()
    # Every sound the page starts is written down, so a test can say which recording was heard.
    tab.add_init_script("localStorage.lang ??= 'hi'; window.heard = []; const go = HTMLMediaElement.prototype.play; HTMLMediaElement.prototype.play = function () { heard.push(this.src); return go.call(this); };")
    tab.wrong = []
    tab.on("pageerror", lambda e: tab.wrong.append(str(e)))
    yield tab
    assert not tab.wrong
    tab.context.close()
    server.shutdown()


def record_and_seal(page, losses: str) -> str:
    page.click("#recPromise")
    page.wait_for_selector("#recPromise.rec")
    page.wait_for_timeout(700)
    page.click("#recPromise")
    page.wait_for_selector("#gotVoice:not([hidden])")
    page.fill("#losses", losses)
    page.fill("#demoWhy", "yeh ghar ka paisa hai")
    page.click("#demoGo")
    page.wait_for_selector("#confirm:not([hidden])")
    page.click("#yes")
    page.wait_for_function("!!(sessionStorage.voice || localStorage['real:voice'])")
    return page.evaluate("sessionStorage.voice || localStorage['real:voice']")


def note_loss(page, amount: str) -> None:
    page.evaluate("document.querySelector('#typeTrade').open = true")
    page.fill("#amount", amount)
    page.click("#lossBtn")


def test_the_mornings_own_recording_plays_on_the_call_and_the_day_is_closed(page):
    page.goto("/app?real")
    mine = record_and_seal(page, "1")
    page.wait_for_selector("#realView:not([hidden])")
    note_loss(page, "900")
    page.wait_for_timeout(800)                                # two taps in one go count as one
    page.click("#lossBtn:has-text('Haan')")
    page.wait_for_selector("#pick:visible")
    assert mine not in page.evaluate("heard")                 # not before it is picked up
    page.click("#pick")
    page.wait_for_function("x => heard.includes(x)", arg=mine)
    page.reload()
    page.wait_for_function("document.querySelector('#pill').textContent.includes('Band') || !document.querySelector('#call').hidden")
    assert page.locator("#recPromise").is_hidden() and page.locator("#lossBtn").is_hidden()


def test_at_the_limit_the_question_and_its_answer_are_both_on_a_small_screen(page):
    page.goto("/app?real")
    record_and_seal(page, "1")
    page.wait_for_selector("#realView:not([hidden])")
    note_loss(page, "900")
    page.wait_for_selector("#amountSay:not([hidden])")
    bar = page.locator("nav.pages").bounding_box()["y"]
    for part in ("#amountSay", "#lossBtn"):
        box = page.locator(part).bounding_box()
        assert box["y"] >= 0 and box["y"] + box["height"] <= bar, part
    page.wait_for_timeout(9000)                               # a slow reader is still asked only once
    page.click("#lossBtn")
    page.wait_for_selector("#pick:visible")


def test_a_finished_loss_typed_in_the_wrong_box_is_not_lost(page):
    page.goto("/app?real")
    record_and_seal(page, "2")
    page.wait_for_selector("#realView:not([hidden])")
    page.fill("#whyText", "1200 ka loss ho gaya")
    page.click("#whyForm button")
    page.click("#wasYes")
    page.click("#heardYes")
    page.wait_for_function("document.querySelector('#count').getAttribute('aria-label').startsWith('1')")


def test_practice_left_open_since_yesterday_starts_again(page):
    page.goto("/app")
    record_and_seal(page, "2")
    page.evaluate("sessionStorage.pdate = '2026-01-01'")
    page.goto("/app")
    page.wait_for_selector("#recPromise:visible")
    assert page.evaluate("sessionStorage.voice") is None


def full_day(page, losses="1"):
    page.goto("/app?real")
    record_and_seal(page, losses)
    page.wait_for_selector("#realView:not([hidden])")


def test_the_call_comes_even_without_internet_and_the_trade_is_sent_later(page):
    full_day(page)
    page.context.set_offline(True)
    note_loss(page, "900")
    page.wait_for_timeout(800)
    page.click("#lossBtn")
    page.wait_for_selector("#pick:visible")
    page.click("#pick")
    page.wait_for_function("heard.some(x => x.startsWith('data:audio'))")
    page.wait_for_selector("#reply:not([hidden])")
    page.wait_for_timeout(1100)
    page.click("#hang")
    page.wait_for_function("document.querySelector('#realForm').inert")      # no more trades while this one waits
    page.context.set_offline(False)
    page.wait_for_selector("#lockTitle:visible", timeout=15000)
    assert page.evaluate("localStorage['real:unsent']") is None and "900" in page.inner_text("#hisaab")


def test_a_missed_pick_up_does_not_silence_the_next_days_call(page):
    page.goto("/app")
    page.evaluate("owed = true; ui.newDay()")
    assert page.evaluate("owed") is False


def test_a_trade_after_the_limit_is_not_called_keeping_the_promise(page):
    page.goto("/app?real")
    past = lambda *results: page.evaluate("x => wentPast({promise: {rules: {max_losses: 2}}, trades: x.map(result => ({result})).reverse()})", list(results))
    assert past(-100, -200, 5000) and not past(-100, 300, -200) and not past(-100)


def test_a_phone_with_a_wrong_date_does_not_open_a_closed_day_again(page):
    full_day(page)
    saved = page.evaluate("localStorage['real:day']")
    page.clock.set_fixed_time("2030-01-01T06:00:00Z")
    page.goto("/")
    page.wait_for_timeout(600)
    assert page.evaluate("localStorage['real:day']") == saved


def test_the_helpline_is_focused_when_a_note_is_heavy(page):
    page.goto("/notes")
    page.fill("#text", "I do not want to live anymore")
    page.click("#save")
    page.wait_for_function("document.activeElement.id === 'careBox'")


def test_the_limit_page_shows_rupees_at_once_and_carries_the_limit_over(page):
    page.goto("/limit")
    assert "8,400" in page.inner_text("#kept .verdict")
    page.fill("#text", "-600 +900 -1200 -2500")
    page.click("#go")
    page.wait_for_selector(".trades .cut")
    assert "2,500" in page.inner_text("#kept .verdict")
    page.click(".trades li:last-child button")
    page.fill(".fix input", "+700")
    page.click(".fix .go")
    page.wait_for_function("document.querySelector('#kept .verdict').textContent.includes('700')")
    page.set_input_files("#file", str(PUBLIC.parent / "sample_trades.csv"))
    page.wait_for_function("document.querySelector('#kept .verdict').textContent.includes('8,400') && !document.querySelector('#kept .tagline')")
    page.click("#kept .go")
    page.wait_for_url("**/app?real&limit=2")
    assert page.input_value("#losses") == "2"


def test_a_practice_day_ends_with_the_rupee_page_and_a_real_day_one_tap_away(page):
    page.goto("/app")
    record_and_seal(page, "1")
    page.click("#skip")
    page.click("#pick")
    page.wait_for_selector("#reply:not([hidden])")
    page.wait_for_timeout(1100)
    page.click("#hang")
    page.wait_for_selector("#lockTitle:visible")
    assert page.get_attribute("#keptCard", "href") == "/limit" and page.locator("#weekCard .realGo").is_visible()
    page.click("#keptCard")
    page.wait_for_selector("#kept .verdict")


def test_every_page_has_the_same_header(page):
    look = """() => { const h = document.querySelector('body > header'), b = h.querySelector('.brand').getBoundingClientRect(), r = h.getBoundingClientRect();
        return [getComputedStyle(h).backgroundColor, Math.round(r.height), Math.round(b.left)].join() }"""
    for width in (375, 1280):
        page.set_viewport_size({"width": width, "height": 800})
        seen = set()
        for name in ("/", "/app", "/learn", "/notes", "/check", "/limit"):
            page.goto(name)
            seen.add(page.evaluate(look))
        assert len(seen) == 1, seen


def test_a_long_status_does_not_push_the_profile_to_a_second_line(page):
    page.goto("/app")
    for width in (320, 360):
        page.set_viewport_size({"width": width, "height": 740})
        page.evaluate("document.querySelector('#pill').textContent = 'Server se connection nahi ho paya'")
        me, brand = page.locator("#header .me").bounding_box(), page.locator("#header .brand").bounding_box()
        assert abs(me["y"] + me["height"] / 2 - brand["y"] - brand["height"] / 2) < 4 and me["x"] + me["width"] <= width


def test_a_closed_real_day_says_so_when_a_new_limit_is_picked(page):
    full_day(page)
    note_loss(page, "900")
    page.wait_for_timeout(800)
    page.click("#lossBtn")
    page.click("#pick")
    page.wait_for_selector("#reply:not([hidden])")
    page.wait_for_timeout(1100)
    page.click("#hang")
    page.wait_for_selector("#lockTitle:visible")
    assert page.locator("#closedNote").is_hidden()
    page.goto("/app?real&limit=2")
    page.wait_for_selector("#closedNote:visible")


def test_the_home_page_shows_one_day_and_the_money_that_stays(page):
    page.goto("/")
    page.locator("#kept").scroll_into_view_if_needed()
    for n, saved, struck in ((1, "2,625", 3), (3, "₹0", 0), (2, "2,250", 1)):
        page.check(f'#kept input[value="{n}"]', force=True)
        page.wait_for_function("x => document.querySelector('.saved .rupees').textContent.includes(x)", arg=saved)
        assert page.locator(".walk .not").count() == struck
    for wait in (3000, 5600, 300):                                    # played again in the middle of the count: the amount is still right
        page.evaluate("play()")
        page.wait_for_timeout(wait)
    page.wait_for_function("document.querySelector('.saved .rupees').textContent === '₹2,250'")
    assert page.get_attribute("#kept .ways0 a:nth-child(2)", "href") == "/app?real&limit=2"


def close_real_day(page):
    full_day(page)
    note_loss(page, "900")
    page.wait_for_timeout(800)
    page.click("#lossBtn")
    page.click("#pick")
    page.wait_for_selector("#reply:not([hidden])")
    page.wait_for_timeout(1100)
    page.click("#hang")
    page.wait_for_selector("#lockTitle:visible")


def test_a_day_counts_only_after_they_say_they_really_stopped(page):
    close_real_day(page)
    assert "real" not in page.evaluate("localStorage.days || ''") and page.locator("#tellHome").is_hidden()
    page.click("#didStop")
    assert "real" in page.evaluate("localStorage.days") and page.locator("#tellHome").is_visible() and page.locator("#askStop").is_hidden()
    page.reload()
    page.wait_for_selector("#lockTitle:visible")
    assert page.locator("#askStop").is_hidden() and "real" in page.evaluate("localStorage.days")


def test_trading_after_the_limit_is_not_counted_as_a_day_kept(page):
    close_real_day(page)
    page.click("#didNot")
    assert "real" not in page.evaluate("localStorage.days || ''") and page.locator("#tellHome").is_hidden()


def test_a_calm_day_can_be_closed_by_choice(page):
    full_day(page, "3")
    page.click("#enough")
    assert page.locator("#lockTitle").is_hidden()                      # asked once more first
    page.click("#enough")
    page.wait_for_selector("#lockTitle:visible")


def test_a_line_that_was_not_understood_never_looks_noted(page):
    full_day(page, "3")
    note_loss(page, "500")
    page.wait_for_function("document.querySelector('#amountSay').textContent.includes('Likh liya')")
    page.fill("#line", "bank nifty mein kuch paisa gaya")
    page.click("#lineForm button")
    page.wait_for_function("document.querySelector('#amountSay').textContent.includes('kuch nahi likha')")
    assert page.input_value("#line") == "bank nifty mein kuch paisa gaya"


def test_the_limit_link_speaks_the_pages_language_and_says_when_it_is_too_late(page):
    page.goto("/")
    page.evaluate("localStorage.lang = 'en'")
    page.goto("/app?real&limit=2")
    page.wait_for_function("document.querySelector('#promiseText').value.startsWith('2 losses and I stop')")
    page.evaluate("localStorage.lang = 'hi'")
    full_day(page, "3")
    page.goto("/app?real&limit=1")
    page.wait_for_selector("#setLimit:visible")


def test_a_recording_deleted_in_one_tab_is_gone_from_the_other(page):
    page.goto("/app")
    record_and_seal(page, "2")
    other = page.context.new_page()
    other.goto("/app")
    other.evaluate("wipeVoice()")
    page.wait_for_function("!sessionStorage.voice && !myVoice")
    other.close()


def test_a_slow_answer_about_words_does_not_hold_up_the_bell(page):
    full_day(page)
    def slow(route):
        if '"do":"/api/why"' in (route.request.post_data or ""):
            return                                                       # never answered
        route.continue_()
    page.route("**/api/do", slow)
    page.fill("#whyText", "telegram par tip aayi hai")
    page.click("#whyForm button")
    page.wait_for_timeout(300)
    note_loss(page, "900")
    page.wait_for_timeout(800)
    page.click("#lossBtn")
    page.wait_for_selector("#pick:visible", timeout=5000)


def test_a_slow_answer_on_the_call_shows_that_it_is_working(page):
    full_day(page)
    note_loss(page, "900")
    page.wait_for_timeout(800)
    page.click("#lossBtn")
    page.click("#pick")
    page.wait_for_selector("#reply:not([hidden])")
    held = []
    page.route("**/api/do", lambda r: held.append(r) if '"do":"/api/answer"' in (r.request.post_data or "") else r.continue_())
    page.fill("#answerText", "bas ek aur")
    page.click("#typeAnswer button")
    page.wait_for_selector("#chat .think")
    while not held:
        page.wait_for_timeout(100)
    held[0].continue_()
    page.wait_for_function("!document.querySelector('#chat .think') && document.querySelectorAll('#chat .b').length > 3")


def test_the_screen_stays_on_while_a_broker_is_watched_and_not_after(page):
    page.add_init_script("window.lock = []; Object.defineProperty(navigator, 'wakeLock', {value: {request: async () => { lock.push('on'); return {release: async () => lock.push('off'), addEventListener() {}} }}})")
    page.goto("/app?real&sample")
    page.wait_for_timeout(3500)
    assert page.evaluate("lock.length") == 0                                # nothing to watch yet
    page.fill("#losses", "5")
    page.fill("#demoWhy", "ghar ka paisa")
    page.click("#demoGo")
    page.click("#yes")
    page.wait_for_function("lock.join() === 'on'", timeout=10000)
    page.evaluate("st.state = 'over'; stayAwake()")
    assert page.evaluate("lock.at(-1)") == "off"


def test_the_last_lesson_leads_to_practice(page):
    page.goto("/learn")
    page.evaluate("localStorage.lessons = JSON.stringify(LESSONS.slice(0, -1).map(l => l.id)); location.hash = LESSONS.at(-1).id")
    page.reload()
    page.wait_for_selector(".next a")
    assert page.get_attribute(".next a", "href") == "/app"
    page.evaluate("localStorage.lessons = JSON.stringify(LESSONS.filter(l => l.id !== 'lot').map(l => l.id)); location.hash = 'lot'")
    page.reload()
    page.wait_for_selector(".next a")
    assert page.get_attribute(".next a", "href") == "/app"


def test_a_wrong_amount_is_corrected_in_the_list(page):
    full_day(page, "3")
    for amount in ("9000", "300"):
        note_loss(page, amount)
        page.wait_for_function("x => document.querySelector('#tradeList').textContent.includes(x)", arg=amount if amount == "300" else "9,000")
    page.click("#tradeList tr:last-child .fixit button")
    page.click("#tradeList .fix2 button:last-of-type")                     # left alone: the list is back as it was
    page.wait_for_selector("#tradeList .fix2", state="detached")
    page.click("#tradeList tr:last-child .fixit button")
    page.fill("#tradeList .fix2 input", "900")
    page.click("#tradeList .fix2 .main")
    page.wait_for_function("document.querySelector('#tradeList').textContent.includes('900') && !document.querySelector('#tradeList').textContent.includes('9,000')")
    assert "300" in page.inner_text("#tradeList")


def test_a_file_from_another_excel_is_read_and_a_bad_one_leaves_no_old_result(page):
    page.goto("/limit")
    rows = (PUBLIC.parent / "sample_trades.csv").read_text(encoding="utf-8")
    page.set_input_files("#file", {"name": "t.csv", "mimeType": "text/csv", "buffer": rows.replace(",", ";").encode()})
    page.wait_for_function("document.querySelector('#kept .verdict').textContent.includes('8,400') && !document.querySelector('#kept .tagline')")
    page.set_input_files("#file", {"name": "x.csv", "mimeType": "text/csv", "buffer": b"a,b\n1,2\n"})
    page.wait_for_selector("#kept .tagline")                              # back to the made-up example
    assert page.inner_text("#say")


def test_with_site_data_blocked_the_app_opens_in_english_like_the_home_page(page):
    page.add_init_script("for (const k of ['localStorage', 'sessionStorage']) Object.defineProperty(window, k, {get() { throw new DOMException('blocked', 'SecurityError') }})")
    page.goto("/app")
    page.wait_for_function("document.querySelector('#recPromise').textContent === 'Say your promise'")


def test_a_poll_of_the_broker_never_drops_a_cry_for_help(page):
    page.goto("/app?real&broker=dummy")
    page.fill("#losses", "3")
    page.click("#demoGo")
    page.click("#yes")
    page.wait_for_selector("#realView:not([hidden])")
    waiting = []
    page.route("**/api/do", lambda r: waiting.append(r) if '"do":"/api/say"' in (r.request.post_data or "") else r.continue_())
    page.evaluate("document.querySelector('#typeTrade').open = true")
    page.fill("#line", "I want to end my life")
    page.click("#lineForm button")
    page.wait_for_timeout(9000)                                          # longer than the page's own look at the broker
    waiting[0].continue_()
    page.wait_for_selector("#careNow:visible")


def test_a_loss_told_but_not_confirmed_is_asked_again_after_leaving_the_page(page):
    full_day(page, "3")
    page.evaluate("document.querySelector('#typeTrade').open = true")
    page.fill("#line", "500 ka loss hua")
    page.click("#lineForm button")
    page.wait_for_selector("#heardYes:visible")
    page.goto("/learn")
    page.goto("/app?real")
    page.wait_for_selector("#heardYes:visible")
    page.click("#heardYes")
    page.wait_for_function("document.querySelector('#tradeList').textContent.includes('500')")
    page.goto("/app?real")
    page.wait_for_timeout(700)
    assert page.locator("#heardYes").is_hidden()


def test_without_a_microphone_the_typing_box_opens(browser, page):
    tab = browser.new_context(viewport=PHONE, base_url=page.context._impl_obj._options.get("baseURL")).new_page()
    tab.add_init_script("localStorage.lang = 'en'; navigator.mediaDevices.getUserMedia = async () => { throw new DOMException('no', 'NotAllowedError') }")
    tab.goto("/app")
    tab.evaluate("st.live = web.live = true; draw(st)")
    tab.click("#recPromise")
    tab.wait_for_selector("#promiseText:visible")
    tab.context.close()


def test_an_old_result_does_not_stay_under_a_new_error(page):
    page.goto("/limit")
    page.fill("#text", "-600 +900 -1200 -2500")
    page.click("#go")
    page.wait_for_selector(".trades")
    page.fill("#text", "")
    page.click("#go")
    page.wait_for_selector("#kept .tagline")
    assert "Trades went on" in page.inner_text("#kept .verdict") or "bhi trade hue" in page.inner_text("#kept .verdict")


def test_a_change_that_would_reach_the_limit_on_the_way_asks_first(page):
    full_day(page, "2")
    for amount, button in (("500", "#gainBtn"), ("100", "#lossBtn"), ("700", "#gainBtn")):
        page.evaluate("document.querySelector('#typeTrade').open = true")
        page.fill("#amount", amount)
        page.click(button)
        page.wait_for_function("x => document.querySelector('#tradeList').textContent.includes(x)", arg=amount)
    page.click("#tradeList tr:last-child .fixit button")
    page.click(".fix2 .main")                                             # nothing changed: nothing is used up
    page.wait_for_selector(".fix2", state="detached")
    assert page.evaluate("st.changes") == 2
    page.click("#tradeList tr:last-child .fixit button")
    page.select_option(".fix2 select", "-1")
    page.click(".fix2 .main")
    page.wait_for_function("document.querySelector('.fix2 .main').textContent.includes('limit')")
    page.fill(".fix2 input", "50")                                        # another amount: asked again
    assert "limit" not in page.inner_text(".fix2 .main")
    page.click(".fix2 .main")
    page.click(".fix2 .main")
    page.wait_for_selector("#pick:visible")
    page.click("#pick")
    page.wait_for_selector("#reply:not([hidden])")
    page.wait_for_timeout(1100)
    page.click("#hang")
    page.wait_for_selector("#askStop:visible")                            # an honest correction is not trading past the limit
