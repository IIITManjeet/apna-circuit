"""The page's ears: when somebody has begun to speak, when they have finished, and when it was only a noise."""
import json
import shutil
import subprocess
from pathlib import Path

import pytest

from apna_circuit import talk

NODE, EARS = shutil.which("node"), Path(__file__).parents[1] / "apna_circuit/static/ears.js"
pytestmark = []


def listen(*parts) -> list:
    """parts: (loudness, how many 20 ms steps, is the app talking). Gives back [what, at which step]."""
    if not NODE:
        pytest.skip("no Node here")
    run = """const j=Ears.Judge(),out=[];let i=0;for(const[l,n,t]of PARTS)for(let k=0;k<n;k++){const w=j.take(l*(.8+.4*((k*7)%10)/10),t&&!j.on);i++;if(w)out.push([w,i])}console.log(JSON.stringify(out))"""
    done = subprocess.run([NODE, "-e", EARS.read_text(encoding="utf-8") + ";" + run.replace("PARTS", json.dumps(parts))], capture_output=True, text=True)
    assert done.returncode == 0, done.stderr
    return json.loads(done.stdout)


names = lambda got: [w for w, _ in got]


def test_a_quiet_room_is_not_speech():
    assert listen((.004, 1000, False)) == []


def test_speech_starts_soon_and_ends_after_a_pause():
    (start, a), (end, b) = listen((.004, 50, False), (.1, 100, False), (.004, 100, False))
    assert (start, end) == ("start", "end") and a - 50 <= 12 and 65 <= b - 150 <= 75


def test_a_short_pause_inside_a_sentence_does_not_cut_it():
    assert names(listen((.004, 50, False), (.1, 60, False), (.004, 60, False), (.1, 60, False), (.004, 100, False))) == ["start", "end"]


def test_the_apps_own_voice_coming_back_is_not_the_person():
    assert listen((.03, 400, True)) == []


def test_the_person_can_cut_in_while_the_app_talks():
    got = listen((.02, 100, True), (.15, 60, True), (.004, 100, False))
    assert names(got) == ["start", "end"] and got[0][1] - 100 <= 16


def test_a_cough_while_the_app_talks_is_nothing():
    assert names(listen((.02, 100, True), (.2, 5, True), (.02, 200, True))) == []
    assert names(listen((.02, 100, True), (.2, 14, True), (.004, 100, False))) == ["start", "short"]


def test_a_fan_that_starts_is_not_speech_for_ever():
    got = listen((.004, 50, False), (.025, 6000, False))
    assert len([w for w, _ in got if w == "start"]) <= 1


def test_only_the_apps_own_words_are_an_echo():
    last = "Loss वापस लाने का मन है, यह समझ आता है। कल सुबह, खुद से इस वक्त के बारे में क्या कहना चाहेंगे?"
    assert talk.is_echo("यह समझ आता है कल सुबह खुद से", last)
    assert not talk.is_echo("नहीं मुझे एक trade और लेना है", last)
    assert not talk.is_echo("yeh ghar ka paisa hai", "पर सुबह आपने खुद कहा था: “yeh ghar ka paisa hai”.")
    assert talk.is_echo("पर सुबह आपने खुद कहा था yeh ghar ka paisa hai", "पर सुबह आपने खुद कहा था: “yeh ghar ka paisa hai”.")
    assert talk.is_echo("पर सुबह आपने खुद कहा था यह घर का पैसा है", "पर सुबह आपने खुद कहा था: “yeh ghar ka paisa hai”.")
    assert not talk.is_echo("खुद से इस वक्त के बारे में कहूंगा कि गलती थी", last)
    assert not talk.is_echo("बस एक और", "बस एक और, छोटा लगता है।") and not talk.is_echo("just one more", "“Just one more” feels small.")
    assert not talk.is_echo("haan", last) and not talk.is_echo("", last) and not talk.is_echo("kuch bhi", "")
    assert not talk.is_echo("मैं मर जाऊंगा", "मैं मर जाऊंगा")       # a cry for help is never thrown away


def test_a_tv_behind_them_does_not_keep_the_sentence_open():
    got = listen((.02, 50, False), (.1, 100, False), (.02, 400, False))
    assert names(got)[:2] == ["start", "end"] and got[1][1] < 260


def test_a_soft_voice_and_a_noisy_room():
    assert names(listen((.01, 50, False), (.034, 100, False), (.01, 100, False))) == ["start", "end"]
    assert names(listen((.003, 50, False), (.013, 100, False), (.003, 100, False))) == ["start", "end"]
    assert names(listen((.02, 400, False))) == []              # a fan that was on from the beginning
    assert names(listen((.02, 60, False), (.12, 60, False), (.02, 100, False))) == ["start", "end"]
