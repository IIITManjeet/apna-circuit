"""Trades that arrive from a broker by themselves. No test here talks to Dhan: its server is replaced."""
import base64
import json
import pathlib
from types import SimpleNamespace as NS

import pytest

from apna_circuit import brokers, web
from apna_circuit.brokers import base

DHAN = brokers.ALL["dhan"]


def closed(rows):
    return brokers.closed([DHAN.read(r) for r in rows])


def fill(n, side, qty, price, sec="1", seg="NSE_FNO", at="2026-12-28 10:00:00", **more):
    return {"orderId": f"o{n}", "exchangeTradeId": f"t{n}", "transactionType": side, "exchangeSegment": seg, "productType": "INTRADAY", "securityId": sec, "tradingSymbol": "NIFTY", "tradedQuantity": qty, "tradedPrice": price, "exchangeTime": at, **more}


def results(*rows):
    return [t["result"] for t in closed(rows)[0]]


# ---- turning orders into finished trades
def test_a_buy_and_a_sell_is_one_trade():
    assert results(fill(1, "BUY", 65, 120), fill(2, "SELL", 65, 105)) == [-975]


def test_many_orders_from_flat_to_flat_are_one_trade():
    assert results(fill(1, "BUY", 65, 100), fill(2, "BUY", 65, 90), fill(3, "SELL", 30, 80), fill(4, "SELL", 100, 80)) == [-1950]


def test_selling_first_and_going_past_zero():
    assert results(fill(1, "SELL", 65, 100), fill(2, "BUY", 65, 110)) == [-650]
    done, still, _ = closed([fill(1, "BUY", 10, 100), fill(2, "SELL", 25, 90), fill(3, "BUY", 15, 80)])
    assert [t["result"] for t in done] == [-100, 150] and still == 0


def test_the_order_of_the_reply_does_not_matter_and_repeats_count_once():
    a, b = fill(1, "BUY", 65, 120, at="2026-12-28 10:00:00"), fill(2, "SELL", 65, 105, at="2026-12-28 10:05:00")
    c, d = fill(3, "BUY", 65, 100, at="2026-12-28 10:06:00"), fill(4, "SELL", 65, 110, at="2026-12-28 10:07:00")
    assert results(d, c, b, a, b, a) == results(a, b, c, d) == [-975, 650]


def test_the_same_second_goes_by_order_number_and_missing_times_are_not_year_one():
    same = [{**fill(n, s, 65, p), "orderId": str(n)} for n, s, p in ((9, "BUY", 100), (10, "SELL", 110), (11, "BUY", 150))]
    assert results(*same) == results(*same[::-1]) == [650]
    assert base.when("0001-01-01 00:00:00", "2026-12-28 10:00:01") == "2026-12-28T10:00:01"


def test_fills_without_a_number_are_all_counted():
    a, b, c = fill(1, "BUY", 65, 100), fill(2, "SELL", 30, 80), fill(2, "SELL", 35, 80)
    for r in (b, c):
        r["exchangeTradeId"] = None
    assert results(a, b, c) == [-1300]
    b["tradedQuantity"] = c["tradedQuantity"] = 32.5
    assert results(a, b, c) == [-1300]


def test_a_loss_of_paise_is_still_a_loss():
    assert results(fill(1, "BUY", 1, 100), fill(2, "SELL", 1, 99.5)) == [-1]


def test_different_contracts_and_an_open_one_do_not_mix():
    done, still, _ = closed([fill(1, "BUY", 65, 100, "ce"), fill(2, "BUY", 65, 100, "pe"), fill(3, "SELL", 65, 90, "pe")])
    assert [t["result"] for t in done] == [-650] and still == 1


def test_commodity_is_left_out_and_said_so():
    assert closed([fill(1, "BUY", 1, 100, seg="MCX_COMM"), fill(2, "SELL", 1, 90, seg="MCX_COMM")]) == ([], 0, 2)


@pytest.mark.parametrize("bad", [{"tradedPrice": "NaN"}, {"tradedPrice": None}, {"tradedQuantity": -5}, {"transactionType": "HOLD"}, {"tradedQuantity": "x"}, {"tradedQuantity": "1e999999"}, {"tradedPrice": "1e99999999"}])
def test_a_trade_that_makes_no_sense_is_trouble_not_calm(bad):
    with pytest.raises(brokers.BrokerError):
        closed([fill(1, "BUY", 65, 100) | bad])
    with pytest.raises(brokers.BrokerError):
        closed(["text"])


# ---- talking to the test server
REAL = ("api.dhan.co", "api.kite.trade", "kite.zerodha.com", "api.upstox.com", "api-hft.upstox.com", "api-v2.upstox.com")


def test_only_test_servers_and_no_real_address_anywhere():
    folder = pathlib.Path(brokers.__file__).parent
    code = "".join(f.read_text("utf-8") for f in folder.glob("*.py"))
    assert not [x for x in REAL if x in code]
    assert {b.server for b in brokers.ALL.values()} == {"", "https://sandbox.dhan.co/v2", "https://sandbox.kite.trade/oms", "https://api-sandbox.upstox.com"} and code.count("https://") == 3


def jwt(d):
    return "h." + base64.urlsafe_b64encode(json.dumps(d).encode()).decode().rstrip("=") + ".s"


@pytest.fixture
def server(monkeypatch):
    box = NS(rows=[], status=200, calls=[], n=0, price=100, refuse=0)
    def request(how, url, **k):
        box.calls.append((how, url, k))
        if how == "post":
            if box.refuse and k["json"]["transactionType"] == "SELL":
                box.refuse -= 1; return NS(status_code=429, json=dict)
            box.n += 1; box.rows.append(fill(box.n, k["json"]["transactionType"], 1, box.price if k["json"]["transactionType"] == "SELL" else 100, seg="NSE_EQ", at=f"2026-12-28 11:{box.n // 60:02d}:{box.n % 60:02d}"))
            return NS(status_code=box.status, json=lambda: {"orderId": f"o{box.n}"})
        return NS(status_code=box.status, json=lambda: box.rows)
    monkeypatch.setenv("DHAN_SANDBOX_TOKEN", jwt({"dhanClientId": "42"})); monkeypatch.delenv("DHAN_SANDBOX_CLIENT_ID", raising=False)
    monkeypatch.setattr(base.requests, "request", request); monkeypatch.setattr(DHAN, "kept", None); return box


def test_the_trade_book_is_asked_once_for_many_pages(server):
    server.rows = [fill(1, "BUY", 1, 100)]
    assert DHAN.book(["o1"]) == DHAN.book(["o1"]) == [DHAN.read(server.rows[0])] and DHAN.book(["o9"]) == [] and len(server.calls) == 1
    how, url, k = server.calls[0]
    assert (how, url, k["headers"]["client-id"], k["allow_redirects"]) == ("get", "https://sandbox.dhan.co/v2/trades", "42", False)


@pytest.mark.parametrize("status,rows,why", [(401, [], "token"), (403, [], "token"), (500, [], "status 500"), (200, {"x": 1}, "not a list"), (200, {"status": "failure", "data": []}, "failure"), (200, ["x"], "not a list")])
def test_every_kind_of_trouble_is_named_and_not_asked_again_at_once(server, status, rows, why):
    server.status, server.rows = status, rows
    for _ in range(3):
        with pytest.raises(brokers.BrokerError, match=why):
            DHAN.book(["o1"])
    assert len(server.calls) == 1


@pytest.mark.parametrize("tok", ["", "bad token\nX: y", "quote\u201dquote", "short"])
def test_a_token_that_cannot_be_one_is_never_sent(server, monkeypatch, tok):
    monkeypatch.setenv("DHAN_SANDBOX_TOKEN", tok)
    with pytest.raises(brokers.BrokerError, match="token"):
        DHAN.book(["o1"])
    assert server.calls == []


# ---- the whole day
@pytest.fixture
def day(monkeypatch):
    monkeypatch.delenv("SARVAM_API_KEY", raising=False)
    box = {"state": None}
    def go(do, text="Agar do loss hue, kyunki ghar ka paisa hai", broker="sample", real=True, **q):
        r = web.run({"do": do, "real": real, "broker": broker, "state": box["state"], "text": text, "q": q}, "9.9.9.9"); box["state"] = r["state"]; return r
    return go


def begin(go, broker="sample", **q):
    go("/api/promise", broker=broker, plain="1", why="ghar ka paisa hai", **{"losses": "2", **q}); return go("/api/confirm", broker=broker)["view"]


def test_sample_trades_arrive_and_the_call_comes_without_typing(day):
    v = begin(day); assert v["trades"] == [] and v["broker"]["kind"] == "sample" and v["brokers"] == []
    seen = [day("/api/sync")["view"] for _ in range(3)]
    assert [x["hisaab"]["result"] for x in seen] == [650, -325, -1625] and [x["ringing"] for x in seen] == [False, False, True]
    assert seen[-1]["trades"][0]["name"] == "NIFTY CALL" and seen[-1]["state"] == "locked"
    assert day("/api/sync")["view"]["hisaab"]["trades"] == 3                       # nothing more is counted after the lock
    assert day("/api/new")["view"]["promise"] is None and begin(day)["trades"] == []


def test_typing_and_removing_are_not_possible_there(day):
    begin(day); assert "broker se" in day("/api/trade", result="500")["refused"]
    with pytest.raises(ValueError):
        day("/api/undo")
    out = day("/api/say", text="500 ka loss")["result"]
    assert out["trades"] == [] and out["missing"] == 0


def test_a_real_day_has_no_broker_and_cannot_get_one_later(day):
    for do in ("/api/sync", "/api/order", "/api/new"):
        with pytest.raises(ValueError):
            day(do, broker="")
    day("/api/state", broker="")
    with pytest.raises(ValueError):
        day("/api/sync", broker="sample")
    assert "broker" not in web.run({"do": "/api/state", "real": True, "broker": "kite", "q": {}}, "1")["view"]


def test_only_my_own_test_orders_are_counted(day, server):
    """Everyone shares one test account. A stranger's orders must not touch my day."""
    server.rows = [fill(901, "BUY", 1, 100), fill(902, "SELL", 1, 40)]
    assert begin(day, "dhan")["hisaab"]["trades"] == 0
    server.rows += [fill(903, "BUY", 1, 100), fill(904, "SELL", 1, 40)]; setattr(DHAN, "kept", None)
    assert day("/api/sync")["view"]["hisaab"]["trades"] == 0
    v = day("/api/order")["view"]; assert v["hisaab"]["trades"] == 1 and v["hisaab"]["losses"] == 0 and v["trades"][0]["result"] == 0
    setattr(DHAN, "kept", None); assert day("/api/sync")["view"]["hisaab"]["trades"] == 1


def test_an_empty_reply_does_not_make_old_trades_new_again(day, server):
    begin(day, "dhan", losses="3"); server.price = 60; day("/api/order"); kept = server.rows
    for rows in ([], kept, [], kept):
        server.rows = list(rows); setattr(DHAN, "kept", None); v = day("/api/sync")["view"]
    assert v["hisaab"]["trades"] == 1 and v["hisaab"]["result"] == -40 and v["state"] == "watching"


def test_several_new_trades_at_once_are_all_counted(day, server):
    begin(day, "dhan", losses="5"); server.price = 60; real = brokers.closed
    server.status = 200; many = lambda fills: ([{"id": f"x{i}", "name": "N", "result": -10 * i} for i in (1, 2, 3)], 0, 0)
    web.brokers.closed = many
    try:
        v = day("/api/sync")["view"]
    finally:
        web.brokers.closed = real
    assert v["hisaab"]["losses"] == 3 and v["hisaab"]["result"] == -60


def test_trouble_is_shown_and_nothing_is_lost(day, server):
    begin(day, "dhan"); server.price = 60; day("/api/order"); server.status = 500; setattr(DHAN, "kept", None)
    v = day("/api/sync")["view"]; assert v["broker"]["trouble"] == "quiet" and v["hisaab"]["result"] == -40
    server.status = 200; setattr(DHAN, "kept", None); assert day("/api/sync")["view"]["broker"]["trouble"] == ""
    server.status = 401; setattr(DHAN, "kept", None); assert day("/api/sync")["view"]["broker"]["trouble"] == "token"


def test_a_refused_sell_is_tried_again(day, server):
    begin(day, "dhan"); server.refuse = 1; assert day("/api/order")["view"]["hisaab"]["trades"] == 1
    server.refuse = 9
    with pytest.raises(ValueError, match="test order nahi liya"):
        day("/api/order")
    server.refuse = 0; assert day("/api/order")["view"]["hisaab"]["trades"] == 2      # a half order left behind is never mixed with mine


def test_no_test_orders_before_the_promise_or_after_the_lock(day, server):
    day("/api/state", broker="dhan")
    with pytest.raises(ValueError):
        day("/api/order", broker="dhan")
    begin(day, "dhan", losses="1"); server.price = 60; assert day("/api/order")["view"]["state"] == "locked"
    server.calls.clear()
    with pytest.raises(ValueError):
        day("/api/order")
    assert server.calls == [] and all(u.startswith("https://sandbox.dhan.co/v2/") for _, u, _ in server.calls)


def test_the_sample_has_no_orders_and_ends(day):
    begin(day, losses="90")
    with pytest.raises(ValueError):
        day("/api/order")
    for _ in range(brokers.ALL["sample"].ENDS + 3):
        v = day("/api/sync")["view"]
    assert v["hisaab"]["trades"] == brokers.ALL["sample"].ENDS and v["broker"]["ended"] is True


def test_the_token_never_reaches_the_page(day, server):
    r = begin(day, "dhan"); out = json.dumps(day("/api/sync"))
    assert DHAN.token() not in out and DHAN.token() not in json.dumps(r) and r["brokers"] == [{"kind": "dhan", "name": "Dhan", "reads": True}]


# ---- every broker behind the same shape
def rows_of(kind, n, side, qty, price, at="10:00:00", **more):
    """The same fill, written the way each broker writes it in its own documents."""
    if kind == "dhan":
        return fill(n, side, qty, price, at=f"2026-12-28 {at}") | more
    other = {"zerodha": {"fill_timestamp": f"2026-12-28 {at}", "order_timestamp": at}, "upstox": {"exchange_timestamp": f"28-Dec-2026 {at}"}}[kind]
    return {"trade_id": f"t{n}", "order_id": f"o{n}", "exchange": "NFO", "tradingsymbol": "NIFTY", "instrument_token": "77", "product": "MIS", "average_price": price, "quantity": qty, "transaction_type": side, **other} | more


OUTSIDE = [k for k, b in brokers.ALL.items() if not b.made_up]


@pytest.mark.parametrize("kind", OUTSIDE)
def test_every_broker_gives_the_same_answer_for_the_same_day(kind):
    b = brokers.ALL[kind]; rows = [rows_of(kind, 1, "BUY", 65, 120), rows_of(kind, 2, "SELL", 30, 105, "10:01:00"), rows_of(kind, 3, "SELL", 35, 105, "10:02:00"), rows_of(kind, 4, "BUY", 65, 100, "10:03:00"), rows_of(kind, 5, "SELL", 65, 110, "10:04:00")]
    for some in (rows, rows[::-1], rows + rows):
        done, still, left = brokers.closed([b.read(r) for r in some])
        assert [t["result"] for t in done] == [-975, 650] and (still, left) == (0, 0)
    assert b.read(rows[0]).at == "2026-12-28T10:00:00"


@pytest.mark.parametrize("kind", OUTSIDE)
def test_every_broker_refuses_a_row_it_cannot_read(kind):
    good = rows_of(kind, 1, "BUY", 65, 120)
    for field in ("transactionType", "tradedPrice", "orderId") if kind == "dhan" else ("transaction_type", "average_price", "order_id"):
        for bad in ({k: v for k, v in good.items() if k != field}, good | {field: None}):
            if field.lower().startswith("order") and bad.get(field, 0) is None:
                continue                                       # such a row is never picked, because it is not one of mine
            with pytest.raises(brokers.BrokerError):
                brokers.ALL[kind].read(bad)


@pytest.mark.parametrize("kind,where", [("dhan", {"exchangeSegment": "MCX_COMM"}), ("zerodha", {"exchange": "MCX"}), ("upstox", {"exchange": "MCX"})])
def test_every_broker_leaves_commodity_out(kind, where):
    assert not brokers.ALL[kind].read(rows_of(kind, 1, "BUY", 1, 100, **where)).counted


REPLIES = {"dhan": {"orderId": "o7"}, "zerodha": {"status": "success", "data": {"order_id": "o7", "NSE:INFY": {"last_price": 1500.0}}}, "upstox": {"status": "success", "data": {"order_ids": ["o7"]}}}
KEYS = {"dhan": ("access-token", "test-token-1"), "zerodha": ("Authorization", "token sandboxdemo:test-token-1"), "upstox": ("Authorization", "Bearer test-token-1")}


@pytest.mark.parametrize("kind", OUTSIDE)
def test_every_broker_sends_its_order_only_to_its_test_server(kind, monkeypatch):
    b, calls = brokers.ALL[kind], []
    monkeypatch.setenv(b.setting, "test-token-1"); monkeypatch.setattr(base.requests, "request", lambda how, url, **k: calls.append((how, url, k)) or NS(status_code=200, json=lambda: REPLIES[kind]))
    assert b.ready() and b.test_order() == ["o7", "o7"]
    posts = [(u, k) for h, u, k in calls if h == "post"]; name, value = KEYS[kind]
    assert len(posts) == 2 and all(u.startswith(b.server + "/") and k["headers"][name] == value and k["allow_redirects"] is False for _, u, k in calls)
    sides = [str(k.get("json", k.get("data"))) for _, k in posts]; assert "BUY" in sides[0] and "SELL" in sides[1]


def test_zerodha_takes_only_a_price_near_the_last_one(monkeypatch):
    b = brokers.ALL["zerodha"]; monkeypatch.setenv(b.setting, "test-token-1"); monkeypatch.setattr(base.requests, "request", lambda *a, **k: NS(status_code=200, json=lambda: REPLIES["zerodha"]))
    assert [b.order(s)[1]["data"]["price"] for s in ("BUY", "SELL")] == ["1515", "1485"] and b.order("BUY")[1]["data"]["order_type"] == "LIMIT"


def test_a_broker_that_cannot_give_trades_back_never_counts(day, monkeypatch):
    b = brokers.ALL["upstox"]; monkeypatch.setenv(b.setting, "test-token-1"); calls = []
    monkeypatch.setattr(base.requests, "request", lambda how, url, **k: calls.append((how, url)) or NS(status_code=200, json=lambda: REPLIES["upstox"]))
    v = begin(day, "upstox"); assert v["broker"]["reads"] is False and "ginti nahi" in v["broker"]["note"] and calls == []
    v = day("/api/order")["view"]; assert v["broker"]["sent"] == 1 and v["hisaab"]["trades"] == 0 and {h for h, _ in calls} == {"post"}


def test_only_brokers_that_are_set_up_are_offered(monkeypatch):
    for k in OUTSIDE:
        monkeypatch.delenv(brokers.ALL[k].setting, raising=False)
    assert brokers.ready() == []
    monkeypatch.setenv("UPSTOX_SANDBOX_TOKEN", "test-token-1"); assert [b["kind"] for b in brokers.ready()] == ["upstox"]


def test_a_broker_without_its_token_says_so(day, monkeypatch):
    monkeypatch.delenv("ZERODHA_SANDBOX_TOKEN", raising=False)
    v = begin(day, "zerodha"); assert v["broker"]["trouble"] == "token" and v["broker"]["ready"] is False and v["state"] == "watching"


def test_the_rest_of_the_app_names_no_broker():
    """If this fails, a broker's own words have leaked out of its file."""
    code = (pathlib.Path(web.__file__)).read_text("utf-8").lower()
    assert not [w for w in ("dhan", "zerodha", "upstox", "tradedquantity", "average_price") if w in code]


# ---- the dummy broker's own screen
def test_the_dummy_broker_counts_what_you_trade_there_after_the_promise():
    box = {"state": None, "fills": []}
    def go(do, **q):
        r = web.run({"do": do, "real": True, "broker": "dummy", "state": box["state"], "text": "Agar do loss hue, kyunki ghar ka paisa hai", "fills": box["fills"], "q": q}, "9.9.9.8"); box["state"] = r["state"]; return r["view"]
    trade = lambda n, a, b: [{"id": str(n), "symbol": "NIFTY CALL", "side": "BUY", "qty": 65, "price": a, "at": f"2026-12-28 10:0{n}:00"}, {"id": str(n) + "1", "symbol": "NIFTY CALL", "side": "SELL", "qty": 65, "price": b, "at": f"2026-12-28 10:0{n}:30"}]
    box["fills"] = trade(1, 120, 100); go("/api/promise", plain="1", why="x", losses="2"); assert go("/api/confirm")["hisaab"]["trades"] == 0
    box["fills"] += trade(2, 120, 110); v = go("/api/sync"); assert v["hisaab"]["result"] == -650 and v["trades"][0]["name"] == "NIFTY CALL"
    box["fills"] = [{"bad": 1}]; assert go("/api/sync")["broker"]["trouble"] == "quiet"
    box["fills"] = trade(1, 120, 100) + trade(2, 120, 110) + trade(3, 100, 90); assert go("/api/sync")["ringing"]
    with pytest.raises(ValueError):
        go("/api/order")


@pytest.mark.parametrize("fills", [None, "x", {}, [1], [{}] * 401])
def test_strange_dummy_orders_are_trouble(fills):
    with pytest.raises(brokers.BrokerError):
        brokers.ALL["dummy"].given(fills)


def test_dummy_orders_never_reach_another_kind_of_day(day):
    r = begin(day); out = web.run({"do": "/api/sync", "real": True, "state": day("/api/state")["state"], "fills": [{"id": "1"}], "q": {}}, "9.9.9.9")
    assert out["view"]["broker"]["kind"] == "sample" and out["view"]["broker"]["trouble"] == "" and r["trades"] == []


def test_the_dummy_screen_says_it_is_not_real():
    page = (pathlib.Path(web.__file__).parent / "broker.html").read_text("utf-8")
    assert "Pretend money" in page and "no order goes anywhere" in page and "fetch(" not in page and "http" not in page.replace("http-equiv", "")
