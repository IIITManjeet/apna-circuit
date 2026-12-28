"""On the call a person may speak without a button, and cut in while the app is talking. A real browser, with a sound file as its microphone."""
import math
import struct
import threading
import wave
from http.server import ThreadingHTTPServer

import pytest

from apna_circuit import sarvam, web
from apna_circuit.web import Meter
from test_in_browser import PHONE, PUBLIC, Site, sync
from test_web import fake

MP3 = (PUBLIC / "static/say-lot-hi.mp3").read_bytes()          # a long voice, so there is something to cut into


def microphone(path, parts):
    """parts: (seconds, is somebody speaking). It rises and falls like syllables: a steady tone is removed as noise by the browser."""
    with wave.open(str(path), "wb") as w:
        w.setnchannels(1), w.setsampwidth(2), w.setframerate(48000)
        for seconds, loud in parts:
            w.writeframes(b"".join(struct.pack("<h", int((9000 if loud else 20) * math.sin(i * .03) * (.15 + .85 * abs(math.sin(i * .00016))))) for i in range(int(48000 * seconds))))


@pytest.fixture
def call(tmp_path, monkeypatch):
    import base64
    monkeypatch.setenv("SARVAM_API_KEY", "k")
    monkeypatch.setenv("LIVE", "on")
    for name in ("METER", "GUESTS", "DAILY"):
        monkeypatch.setattr(web, name, Meter(10**6, 10**6))
    said, base = {"text": "ek aur trade leta hoon", "sent": []}, fake([])

    def post(path, **kw):
        if path == "/speech-to-text":
            said["sent"].append(kw["files"]["file"])
            return {"transcript": said["text"]}
        if path == "/text-to-speech":
            return {"audios": [base64.b64encode(MP3).decode()]}
        return base(path, **kw)
    monkeypatch.setattr(sarvam, "_post", post)
    server = ThreadingHTTPServer(("127.0.0.1", 0), Site)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    with sync.sync_playwright() as p:
        opened = []

        def go(parts):
            microphone(tmp_path / "mic.wav", parts)
            try:
                b = p.chromium.launch(args=["--use-fake-ui-for-media-stream", "--use-fake-device-for-media-stream", f"--use-file-for-fake-audio-capture={tmp_path / 'mic.wav'}%noloop", "--autoplay-policy=no-user-gesture-required"])
            except sync.Error as e:
                pytest.skip(f"no Chromium here: {str(e)[:60]}")
            opened.append(b)
            tab = b.new_context(viewport=PHONE, permissions=["microphone"], base_url=f"http://127.0.0.1:{server.server_port}").new_page()
            tab.add_init_script("localStorage.lang ??= 'hi'")
            tab.wrong = []
            tab.on("pageerror", lambda e: tab.wrong.append(str(e)))
            tab.goto("/app?real")
            tab.evaluate("document.querySelector('#typeBox').open = true")
            tab.wait_for_function("!document.querySelector('#typeBox').hidden")
            tab.fill("#promiseText", "ek loss hua toh band")
            tab.click("#typePromise button")
            tab.wait_for_selector("#confirm:not([hidden])")
            tab.click("#yes")
            tab.wait_for_selector("#realView:not([hidden])")
            tab.evaluate("document.querySelector('#typeTrade').open = true")
            tab.fill("#amount", "900")
            tab.click("#lossBtn")
            tab.wait_for_timeout(800)
            tab.click("#lossBtn:has-text('Haan')")
            tab.click("#pick")
            return tab
        yield go, said
        for b in opened:
            b.close()
    server.shutdown()


def test_they_cut_in_while_the_app_talks_and_are_answered(call):
    go, said = call
    tab = go([(1.5, False), (1.5, True), (30, False)])
    tab.wait_for_selector("#free:visible")
    assert tab.locator("#recAnswer").is_hidden()
    tab.wait_for_function("held === true", timeout=6000)      # the voice stops for them
    tab.wait_for_selector("#chat .b.me", timeout=8000)
    assert "ek aur trade" in tab.locator("#chat .b.me").first.inner_text()
    name, sound, kind = said["sent"][-1]
    assert kind == "audio/wav" and sound[:4] == b"RIFF" and len(sound) < 120_000
    tab.click("#hang")
    tab.wait_for_function("ears === null")                     # the mic never stays on after the call
    assert not tab.wrong


def test_its_own_voice_in_the_mic_is_thrown_away_and_it_goes_on(call):
    go, said = call
    said["text"] = "अब क्या बदल गया"
    tab = go([(1.5, False), (1.5, True), (30, False)])
    tab.wait_for_function("held === true", timeout=6000)
    tab.wait_for_function("nothing === 1", timeout=8000)
    assert tab.locator("#chat .b.me").count() == 0
    assert tab.evaluate("held === false && !!playing && !player.paused")
    assert not tab.wrong


def test_silence_sends_nothing_and_the_mic_can_be_turned_off(call):
    go, said = call
    tab = go([(40, False)])
    tab.wait_for_selector("#free:visible")
    tab.wait_for_timeout(3000)
    assert said["sent"] == []
    tab.click("#freeGo")
    tab.wait_for_selector("#recAnswer:visible")
    assert tab.evaluate("ears === null && localStorage.freeMic === 'off'")
    assert not tab.wrong


def slowly(said, answers, seconds=2.5):
    """Saaras takes its time, and says what it would have heard: the longer the sound, the further down the list."""
    import time as t
    real = sarvam._post

    def post(path, **kw):
        if path == "/speech-to-text":
            said["text"] = answers[len(kw["files"]["file"][1]) > 120_000]
            t.sleep(seconds)
        return real(path, **kw)
    sarvam._post = post


def test_a_sentence_with_a_pause_in_it_is_one_answer(call):
    go, said = call
    slowly(said, ["mujhe lagta hai", "mujhe lagta hai ek aur trade leta hoon"])
    tab = go([(3, False), (1.2, True), (2, False), (2, True), (30, False)])
    tab.wait_for_selector("#chat .b.me", timeout=25000)
    tab.wait_for_timeout(4000)
    assert [x.inner_text() for x in tab.locator("#chat .b.me").all()] == ["mujhe lagta hai ek aur trade leta hoon"]
    assert tab.locator("#reply").is_visible() and tab.evaluate("web.excuses.length") == 1      # one turn, and the talk goes on
    assert not tab.wrong


def test_a_cry_for_help_with_more_words_after_it_keeps_the_helpline(call):
    go, said = call
    slowly(said, ["main mar jaana chahta hoon", "main mar jaana chahta hoon bas ab kuch nahi bacha"])
    tab = go([(3, False), (1.2, True), (2, False), (2, True), (3, False), (2, True), (30, False)])
    tab.wait_for_function("document.querySelector('#hang').textContent === 'Theek hai'", timeout=25000)
    tab.wait_for_timeout(8000)
    assert tab.locator("#hang").inner_text() == "Theek hai" and "14416" in tab.locator("#chat .b.us").last.inner_text()
    assert tab.evaluate("ears === null") and not tab.wrong


def test_a_cough_or_the_mic_button_while_it_thinks_does_not_lose_the_answer(call):
    go, said = call
    slowly(said, ["ek aur trade leta hoon"] * 2, 3)
    tab = go([(3, False), (1.2, True), (2.2, False), (.2, True), (30, False)])
    tab.wait_for_selector("#chat .b.me", timeout=25000)
    assert tab.locator("#chat .b.me").count() == 1 and not tab.wrong


def test_turning_the_mic_off_sends_what_was_said(call):
    go, said = call
    tab = go([(3, False), (4, True), (30, False)])
    tab.wait_for_function("ears?.hearing", timeout=20000)
    tab.wait_for_timeout(900)
    tab.click("#freeGo")
    tab.wait_for_selector("#chat .b.me", timeout=15000)
    assert tab.evaluate("ears === null") and tab.locator("#chat .b.me").count() == 1 and not tab.wrong


def test_after_two_noises_they_are_still_heard(call):
    go, said = call
    said["text"] = ""
    tab = go([(2, False), (1, True), (3, False), (1, True), (3, False), (1.5, True), (30, False)])
    tab.wait_for_function("nothing === 2", timeout=20000)
    said["text"] = "ek aur trade leta hoon"
    tab.wait_for_selector("#chat .b.me", timeout=15000)
    assert not tab.wrong


def test_a_hidden_page_or_a_second_microphone_never_opens_by_accident(call):
    go, said = call
    tab = go([(60, False)])
    tab.wait_for_selector("#free:visible")
    tab.evaluate("""() => { earsOff(); window.mics = []; const real = navigator.mediaDevices.getUserMedia.bind(navigator.mediaDevices);
        navigator.mediaDevices.getUserMedia = async x => { await new Promise(r => setTimeout(r, 700)); const s = await real(x); mics.push(s); return s; }; }""")
    tab.click("#freeGo")
    tab.click("#recAnswer")
    tab.wait_for_selector("#recAnswer.rec")
    tab.wait_for_timeout(1200)
    assert tab.evaluate("ears === null && mics.flatMap(s => s.getTracks()).filter(t => t.readyState === 'live').length === 1")
    assert not tab.wrong


def test_noise_costs_nobody_their_turns(call, monkeypatch):
    go, said = call
    for name in ("METER", "DAILY"):
        monkeypatch.setattr(web, name, Meter(12, 100))
    said["text"] = ""
    tab = go([(2, False), (1, True), (30, False)])
    tab.wait_for_selector("#free:visible")                    # the pickup itself is counted
    before = sum(map(len, web.METER.seen.values()))
    tab.wait_for_function("nothing === 1", timeout=20000)
    assert sum(map(len, web.METER.seen.values())) == before


def reply_by_turn(said, answers):
    """Each request to Saaras: (seconds it takes, what it hears), or an error."""
    import time as t
    real, left = sarvam._post, iter(answers)

    def post(path, **kw):
        if path == "/speech-to-text":
            wait, words = next(left, (0, ""))
            t.sleep(wait)
            if words is None:
                raise sarvam.SarvamError("Could not reach Sarvam")
            said["text"] = words
        return real(path, **kw)
    sarvam._post = post


CRY = "main mar jaana chahta hoon"


def helped(tab):
    tab.wait_for_function("document.querySelector('#hang').textContent === 'Theek hai'", timeout=25000)
    tab.wait_for_timeout(5000)
    assert "14416" in tab.locator("#chat .b.us").last.inner_text() and tab.locator("#hang").inner_text() == "Theek hai" and not tab.wrong


def test_a_cry_is_answered_even_if_they_type_something_else_meanwhile(call):
    go, said = call
    reply_by_turn(said, [(4, CRY)])
    tab = go([(3, False), (1.2, True), (40, False)])
    tab.wait_for_function("!!asking", timeout=20000)
    tab.fill("#answerText", "kuch nahi")
    tab.press("#answerText", "Enter")
    helped(tab)


def test_a_cry_is_answered_even_if_what_came_after_it_fails(call):
    go, said = call
    reply_by_turn(said, [(3, CRY), (0, None), (0, None)])
    tab = go([(3, False), (1.2, True), (2, False), (2, True), (40, False)])
    helped(tab)


def test_the_first_part_is_answered_if_the_second_try_fails(call):
    go, said = call
    reply_by_turn(said, [(3, "ek aur trade leta hoon"), (0, None), (0, None)])
    tab = go([(3, False), (1.2, True), (2, False), (2, True), (40, False)])
    tab.wait_for_selector("#chat .b.me", timeout=25000)
    assert tab.locator("#chat .b.me").count() == 1 and tab.evaluate("web.excuses.length <= 1 && !asking") and not tab.wrong


def test_hanging_up_does_not_lose_a_cry(call):
    go, said = call
    reply_by_turn(said, [(4, CRY)])
    tab = go([(3, False), (1.2, True), (2, False), (2, True), (40, False)])
    tab.wait_for_function("!!asking", timeout=20000)
    tab.wait_for_timeout(1500)
    tab.click("#hang")
    tab.wait_for_selector("#care:visible, #careNow:visible", timeout=20000)
    assert not tab.wrong


def test_long_real_speech_is_not_cut_and_never_longer_than_saaras_can_hear(call, monkeypatch):
    import shutil, subprocess, sys
    if not shutil.which("ffmpeg"):
        pytest.skip("no ffmpeg here")
    go, said = call
    slowly(said, ["ek aur trade leta hoon"] * 2, 2)

    def mic(path, parts):                                     # 14 seconds of a real voice, 2 of quiet, 14 more
        voice = str(PUBLIC / "static/say-spread-hi.mp3")
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", voice, "-i", voice, "-filter_complex",
                        "[0]atrim=0:14,adelay=2000,apad=pad_dur=2[a];[1]atrim=0:14,apad=pad_dur=30[b];[a][b]concat=n=2:v=0:a=1", "-ar", "48000", "-ac", "1", str(path)], check=True)
    monkeypatch.setattr(sys.modules[__name__], "microphone", mic)
    tab = go([])
    tab.wait_for_timeout(40000)
    long = [len(s[1]) / 32000 for s in said["sent"]]
    assert len(long) == 2 and all(13 < x < 28 for x in long), long
    assert tab.locator("#chat .b.me").count() >= 1 and not tab.wrong


def test_a_cry_said_while_the_first_piece_waits_survives_a_failure_and_hanging_up(call):
    go, said = call
    reply_by_turn(said, [(2, None), (3, None), (0, CRY)])
    helped(go([(3, False), (1.2, True), (2, False), (1.5, True), (40, False)]))


def test_a_cry_that_waited_when_they_hung_up_is_still_seen(call):
    go, said = call
    reply_by_turn(said, [(6, "ek aur trade leta hoon"), (0, CRY)])
    tab = go([(3, False), (1.2, True), (2, False), (1.2, True), (40, False)])
    tab.wait_for_function("asking && asking.mine.due", timeout=20000)
    tab.click("#hang")
    tab.wait_for_selector("#care:visible, #careNow:visible", timeout=20000)
    assert not tab.wrong


def test_after_one_cry_the_next_call_still_listens_to_typing_and_to_speech(call):
    go, said = call
    reply_by_turn(said, [(0, CRY), (0, CRY)])
    tab = go([(3, False), (1.2, True), (60, False)])
    helped(tab)
    tab.click("#hang")
    tab.evaluate("pick()")
    tab.wait_for_selector("#answerText:visible")
    tab.wait_for_timeout(1200)
    tab.fill("#answerText", "ek aur trade leta hoon")
    tab.press("#answerText", "Enter")
    tab.wait_for_selector("#chat .b.me", timeout=15000)
    tab.fill("#answerText", CRY)
    tab.press("#answerText", "Enter")
    helped(tab)


def test_a_cry_spoken_while_a_typed_answer_is_worked_out_is_heard(call):
    import time as t
    go, said = call
    real = sarvam._post

    def post(path, **kw):
        if path == "/v1/chat/completions" and t.time() > post.after:
            t.sleep(5)
        return CRY and {"transcript": CRY} if path == "/speech-to-text" else real(path, **kw)
    post.after = t.time() + 10**6
    sarvam._post = post
    tab = go([(5, False), (1.5, True), (60, False)])
    tab.wait_for_selector("#free:visible")
    post.after = 0
    tab.fill("#answerText", "ek aur trade leta hoon")
    tab.press("#answerText", "Enter")
    helped(tab)


def test_a_piece_that_was_not_sent_is_never_dropped(call):
    go, said = call
    reply_by_turn(said, [(33, "ek aur trade leta hoon"), (0, "aur bhi"), (0, CRY), (0, CRY)])
    tab = go([(2, False), (10, True), (2, False), (10, True), (2, False), (10, True), (60, False)])
    tab.wait_for_timeout(45000)                               # the first answer takes 33 seconds
    helped(tab)
