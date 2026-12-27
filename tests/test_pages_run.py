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
