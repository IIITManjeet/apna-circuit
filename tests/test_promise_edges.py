"""Ways round the promise that a tester found, now closed."""
from datetime import datetime, time

from pathlib import Path

import pytest

from apna_circuit import web
from apna_circuit.day import Refused
from apna_circuit.engine import Rules


def visit(rules, at=(9, 20)):
    v = web.Visit(None, "1.1.1.1")
    v.pending = (rules, "vaada", "", None)
    v.confirm()
    v.jump(datetime.combine(v.today, time(*at)))
    return v


def test_no_new_trade_lands_after_the_stop_time():
    v = visit(Rules(stop_time=time(9, 30)), (9, 29))
    with pytest.raises(Refused, match="band"):
        v.order("NIFTY CE", "buy")
    assert not v.broker.open_positions().get("NIFTY CE") and v.day.state(v.now()) != "watching"


def test_two_trades_means_two():
    v = visit(Rules(max_trades=2))
    v.order("NIFTY CE", "buy"); v.order("NIFTY PE", "buy"); v.order("NIFTY PE", "sell")
    with pytest.raises(Refused, match="2 trade"):
        v.order("NIFTY PE", "buy")
    v.order("NIFTY CE", "sell")
    assert v.day.state(v.now()) in ("locked", "locking")


def test_closing_is_always_allowed():
    v = visit(Rules(stop_time=time(9, 30)), (9, 20))
    v.order("NIFTY CE", "buy")
    v.jump(datetime.combine(v.today, time(9, 40)))
    v.order("NIFTY CE", "sell")
    assert not v.broker.open_positions().get("NIFTY CE")


def test_an_open_loss_counts_towards_the_rupee_limit():
    v = visit(Rules(max_daily_loss=500))
    v.order("NIFTY CE", "buy")
    v.drop("NIFTY CE")                                            # 14 x 65 = 910 down, nothing sold
    assert v.day.state(v.now()) == "close_first" and v.view()["ringing"]
    with pytest.raises(Refused):
        v.order("NIFTY CE", "buy")
    v.order("NIFTY CE", "sell")
    assert v.day.state(v.now()) == "locked"


def test_an_open_gain_never_hides_a_booked_loss():
    v = visit(Rules(max_daily_loss=900))
    v.order("NIFTY CE", "buy"); v.order("NIFTY PE", "buy")
    v.prices["NIFTY PE"] = 200.0; v.drop("NIFTY CE")
    v.order("NIFTY CE", "sell")
    assert v.day.state(v.now()) in ("close_first", "locked")


def test_the_open_loss_is_seen_from_the_browsers_prices():
    first = web.run({"do": "/api/state"}, "1.1.1.1")
    v = web.Visit(first["state"], "1.1.1.1"); v.pending = (Rules(max_daily_loss=500), "vaada", "", None); v.confirm(); v.order("NIFTY CE", "buy")
    out = web.run({"do": "/api/state", "state": v.token(), "prices": {"NIFTY CE": 100}}, "1.1.1.1")
    assert out["view"]["ringing"] and out["view"]["state"] == "close_first"


def test_an_open_gain_does_not_soften_the_limit():
    v = visit(Rules(max_daily_loss=900))
    v.order("NIFTY PE", "buy"); v.order("NIFTY CE", "buy")
    v.prices["NIFTY PE"] = 150.0                                  # +2600 open
    v.prices["NIFTY CE"] = 106.0
    v.order("NIFTY CE", "sell")                                   # -910 booked
    assert v.day.state(v.now()) == "close_first"
    w = visit(Rules(max_daily_loss=1500)); w.order("NIFTY CE", "buy"); w.order("NIFTY PE", "buy"); w.prices["NIFTY PE"] = 150.0; w.prices["NIFTY CE"] = 106.0; w.order("NIFTY CE", "sell")
    assert w.day.state(w.now()) == "watching"


def test_reaching_the_limit_exactly_counts():
    v = visit(Rules(max_daily_loss=650))
    v.order("NIFTY CE", "buy"); v.prices["NIFTY CE"] = 110.0; v.day.tick(v.now())
    assert v.day.state(v.now()) == "close_first"


def test_the_page_keeps_its_pauses():
    """Small guards against someone removing these by mistake. The browser runs cover how they behave."""
    page = (Path(__file__).parents[1] / "apna_circuit" / "page.html").read_text("utf-8")
    assert "if(knows&&!pause&&!adding)return buyNow();" in page and "...(pause?[gone(),fresh()]:[]),...(adding?[more2()]:[])" in page
    assert "$('shutAll').hidden=!['close_first','locking'].includes(s.state)" in page and "$('quiet').onclick=()=>{bell.stop()" in page


def test_the_bell_is_a_file_so_the_silent_switch_does_not_mute_it():
    here = Path(__file__).parents[1] / "apna_circuit"
    page = (here / "page.html").read_text("utf-8")
    assert (here / "static" / "bell.mp3").stat().st_size > 20_000 and "src:'/static/bell.mp3'" in page and "bell.ring(true);navigator.vibrate" in page


def test_the_published_site_has_every_sound_and_picture():
    """The bell was once left out of git: it worked here and was silent on the site. On a fresh copy this fails if a file is missing."""
    import subprocess
    root = Path(__file__).parents[1]; ours, site = root / "apna_circuit" / "static", root / "public" / "static"
    kept = set(subprocess.run(["git", "ls-files", "public/static", "apna_circuit/static"], cwd=root, capture_output=True, text=True).stdout.split("\n"))
    for f in ours.iterdir():
        if f.is_file():
            assert (site / f.name).read_bytes() == f.read_bytes(), f.name
            assert not kept - {""} or {f"public/static/{f.name}", f"apna_circuit/static/{f.name}"} <= kept, f.name


def test_every_page_has_the_logo_as_its_icon():
    import json
    root = Path(__file__).parents[1] / "public"
    assert (root / "favicon.ico").read_bytes()[:4] == b"\0\0\1\0"
    for page in root.glob("*.html"):
        if page.stem != "broker":
            text = page.read_text(encoding="utf-8")
            assert all(x in text for x in ('href="/favicon.ico"', 'href="/static/logo.svg"', 'href="/static/logo-180.png"', 'href="/static/site.webmanifest"')), page.name
    for icon in json.loads((root / "static/site.webmanifest").read_text())["icons"]:
        assert (root / icon["src"].lstrip("/")).is_file()
