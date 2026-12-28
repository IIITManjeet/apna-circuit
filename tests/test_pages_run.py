"""Every script on the site must at least be readable by a JavaScript engine. One wrong name can stop a whole page."""
import re
import shutil
import subprocess
from pathlib import Path

import pytest

HERE = Path(__file__).parents[1] / "apna_circuit"
NODE = shutil.which("node")


def scripts():
    for f in sorted((HERE / "static").glob("*.js")):
        yield f.name, f.read_text(encoding="utf-8")
    for f in sorted(HERE.glob("*.html")):
        for i, code in enumerate(re.findall(r"<script>(.*?)</script>", f.read_text(encoding="utf-8"), re.S)):
            yield f"{f.name} {i}", code


@pytest.mark.skipif(not NODE, reason="needs node")
@pytest.mark.parametrize("name,code", list(scripts()), ids=lambda x: x if len(x) < 40 else "")
def test_the_script_can_be_read(name, code, tmp_path):
    f = tmp_path / "x.js"
    f.write_text(code, encoding="utf-8")
    done = subprocess.run([NODE, "--check", str(f)], capture_output=True, text=True)
    assert done.returncode == 0, f"{name}: {done.stderr[:300]}"


def last_loss(orders: str) -> str:
    page = (HERE / "page.html").read_text(encoding="utf-8")
    code = re.search(r"function lastLoss\(orders\)\{.*\}\n", page).group()
    return subprocess.run([NODE, "-e", code + f"console.log(JSON.stringify(lastLoss({orders})))"], capture_output=True, text=True).stdout.strip()


@pytest.mark.skipif(not NODE, reason="needs node")
def test_the_pause_asks_about_the_trade_that_lost():
    # newest first, as the server sends them: two buys averaged at 110, sold at 100, then a winning trade
    orders = """[{side:'sell',symbol:'PE',qty:'65',price:90},{side:'buy',symbol:'PE',qty:'65',price:80},
      {side:'sell',symbol:'CE',qty:'130',price:100},{side:'buy',symbol:'CE',qty:'65',price:100},{side:'buy',symbol:'CE',qty:'65',price:120}]"""
    assert last_loss(orders) == '{"symbol":"CE","qty":130,"avg":110,"price":100,"d":10}'
    assert last_loss("[{side:'buy',symbol:'CE',qty:65,price:100}]") == "null"
    assert last_loss("[{side:'sell',symbol:'CE',qty:'65',price:7.88},{side:'buy',symbol:'CE',qty:'65',price:7.88}]") == "null"      # breakeven, whatever floats do


def test_the_home_page_says_what_this_is_before_anything_else():
    home, css = (HERE / "home.html").read_text("utf-8"), (HERE / "static/site.css").read_text("utf-8")
    assert home.index("practice app for people who trade options") < home.index('href="/app" data-h="Ek minute') < home.index('id="ticket"')
    assert ".ways0 a{" not in css                    # this once hid the words on the main button: cream on cream


def test_a_link_to_a_folded_part_of_the_home_page_still_has_somewhere_to_go():
    home = (HERE / "home.html").read_text("utf-8")
    folded = home[home.index('id="more"'):home.index("</main>")]
    assert 'href="/#exist"' in (HERE / "page.html").read_text("utf-8") and 'id="exist"' in folded
    for lang in ("en", "hi"):
        assert (HERE / f"static/call-{lang}.mp3").stat().st_size > 50_000


def test_one_type_scale_for_every_page():
    """Six sizes and two weights, from type.css. A new odd size here is how 25 of them crept in before."""
    import re
    from pathlib import Path
    root = Path(__file__).parents[1] / "apna_circuit"
    page = (root / "page.html").read_text("utf-8"); app = page[page.index("<style>"):page.index("</style>")]
    for css in ((root / "static" / "site.css").read_text("utf-8"), app):
        css = "\n".join(x for x in css.split("\n") if "svg text" not in x)
        assert not re.findall(r"font-size:\s*[\d.]+(?:px|em|rem)|font:[^;}]*?\b\d+px[/ ]", css) and not re.findall(r"font-weight:\s*\d+", css)


def screen_state() -> str:
    page = (HERE / "page.html").read_text("utf-8")
    return page[page.index("const DAY={"):page.index("$('header').inert=ui.busy}") + len("$('header').inert=ui.busy}")]


def test_only_one_place_shows_and_hides_the_boxes():
    rest = (HERE / "page.html").read_text("utf-8").replace(screen_state(), "")
    for box in "heard tellPad pauseBox careNow gotVoice call dock ringBox talkBox ringCare reply".split():
        assert f"$('{box}').hidden=" not in rest, box
    assert "$('realSay').textContent=" not in rest and "$('header').inert=" not in rest


@pytest.mark.skipif(not NODE, reason="needs node")
def test_a_new_day_and_an_ended_call_leave_nothing_behind():
    fake = "let callId=0,st=null;const JOIN='',all={},$=id=>all[id]??={hidden:null,textContent:''};"
    check = """
      const seen=()=>['heard','tellPad','pauseBox','careNow','call','dock','ringBox','talkBox','reply'].filter(x=>!$(x).hidden).join();
      const out=[];ui.set({});out.push(seen());
      ui.set({heard:{trades:[-5]},pause:true,care:true,say:'x',sure:{of:'5',at:1}});ui.set({call:'talk',reply:true});out.push(seen());
      ui.newDay();out.push(seen(),$('realSay').textContent,ui.sure);          // a live call is not cut by midnight
      const id=callId;ui.endCall();out.push(seen(),callId!==id,ui.busy);
      try{ui.set({puase:true});out.push('typo passed')}catch{out.push('typo caught')}
      console.log(JSON.stringify(out))"""
    done = subprocess.run([NODE, "-e", fake + screen_state() + ";" + check], capture_output=True, text=True)
    assert done.stdout.strip() == ('["tellPad,dock","heard,pauseBox,careNow,call,talkBox,reply","tellPad,call,talkBox,reply","",null,'
                                   '"tellPad,dock",true,false,"typo caught"]'), done.stdout + done.stderr


def test_the_screen_state_is_used_where_it_matters():
    page = (HERE / "page.html").read_text("utf-8")
    body = lambda start: page[page.index(start):].split("\n")[0]
    assert "if(!s.promise&&st?.promise){nextLook=0;ui.newDay();morningNote()}" in body("let since=TODAY();function draw")
    assert "if(ui.busy||st.state!=='watching')return" in body("async function suggest").split("ui.set({pause:true})")[0]      # nothing speaks over a ringing bell
    assert "ui.set({call:'ring',pause:false,heard:null})" in page[page.index("function ring()"):page.index("const SCRIPT")]
    assert "},'ringBox');" in page[page.index("const pick=act("):page.index("$('pick').onclick")]                               # picking up never waits for something else


@pytest.mark.skipif(not NODE, reason="needs node")
def test_lists_are_built_again_only_when_they_change():
    page = (HERE / "page.html").read_text("utf-8")
    code = page[page.index("const same="):].split("\n")[0]
    out = subprocess.run([NODE, "-e", code + "\nconst b={};console.log([same(b,[1]),same(b,[1]),same(b,[1,2]),same(b,[]),same(b,[])].map(Boolean).join())"], capture_output=True, text=True).stdout
    assert out.strip() == "false,true,false,false,true"


def test_every_lesson_card_has_the_same_shape_and_a_place_on_the_shelf():
    css, lib = (HERE / "static/site.css").read_text("utf-8"), (HERE / "static/library.js").read_text("utf-8")
    assert "grid-auto-rows:1fr" in css and 'id="all"' in (HERE / "learn.html").read_text("utf-8")
    import re
    ids = re.findall(r"^  \{ id: '(\w+)'", lib, re.M); shelf = lib[lib.index("const SHELF"):lib.index("const shelf")]
    assert len(ids) == 13 and all(i in shelf for i in ids)
