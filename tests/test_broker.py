"""Trades that arrive from a broker by themselves. No test here talks to Dhan: its server is replaced."""
import base64
import json
import pathlib
from types import SimpleNamespace as NS

import pytest

from apna_circuit import dhan, web


def fill(n, side, qty, price, sec="1", seg="NSE_FNO", at="2026-12-28 10:00:00", **more):
    return {"orderId": f"o{n}", "exchangeTradeId": f"t{n}", "transactionType": side, "exchangeSegment": seg, "productType": "INTRADAY", "securityId": sec, "tradingSymbol": "NIFTY", "tradedQuantity": qty, "tradedPrice": price, "exchangeTime": at, **more}


def results(*rows):
    return [t["result"] for t in dhan.closed(list(rows))[0]]


# ---- turning orders into finished trades
def test_a_buy_and_a_sell_is_one_trade():
    assert results(fill(1, "BUY", 65, 120), fill(2, "SELL", 65, 105)) == [-975]


def test_many_orders_from_flat_to_flat_are_one_trade():
    assert results(fill(1, "BUY", 65, 100), fill(2, "BUY", 65, 90), fill(3, "SELL", 30, 80), fill(4, "SELL", 100, 80)) == [-1950]


def test_selling_first_and_going_past_zero():
    assert results(fill(1, "SELL", 65, 100), fill(2, "BUY", 65, 110)) == [-650]
    done, still, _ = dhan.closed([fill(1, "BUY", 10, 100), fill(2, "SELL", 25, 90), fill(3, "BUY", 15, 80)])
    assert [t["result"] for t in done] == [-100, 150] and still == 0


def test_the_order_of_the_reply_does_not_matter_and_repeats_count_once():
    a, b = fill(1, "BUY", 65, 120, at="2026-12-28 10:00:00"), fill(2, "SELL", 65, 105, at="2026-12-28 10:05:00")
    c, d = fill(3, "BUY", 65, 100, at="2026-12-28 10:06:00"), fill(4, "SELL", 65, 110, at="2026-12-28 10:07:00")
    assert results(d, c, b, a, b, a) == results(a, b, c, d) == [-975, 650]


def test_the_same_second_goes_by_order_number_and_missing_times_are_not_year_one():
    same = [{**fill(n, s, 65, p), "orderId": str(n)} for n, s, p in ((9, "BUY", 100), (10, "SELL", 110), (11, "BUY", 150))]
    assert results(*same) == results(*same[::-1]) == [650]
    assert dhan._when({"exchangeTime": "0001-01-01 00:00:00", "createTime": "2026-12-28 10:00:01"}) == "2026-12-28T10:00:01"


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
    done, still, _ = dhan.closed([fill(1, "BUY", 65, 100, "ce"), fill(2, "BUY", 65, 100, "pe"), fill(3, "SELL", 65, 90, "pe")])
    assert [t["result"] for t in done] == [-650] and still == 1


def test_commodity_is_left_out_and_said_so():
    assert dhan.closed([fill(1, "BUY", 1, 100, seg="MCX_COMM"), fill(2, "SELL", 1, 90, seg="MCX_COMM")]) == ([], 0, 2)


@pytest.mark.parametrize("bad", [{"tradedPrice": "NaN"}, {"tradedPrice": None}, {"tradedQuantity": -5}, {"transactionType": "HOLD"}, {"tradedQuantity": "x"}, {"tradedQuantity": "1e999999"}, {"tradedPrice": "1e99999999"}])
def test_a_trade_that_makes_no_sense_is_trouble_not_calm(bad):
    with pytest.raises(dhan.BrokerError):
        dhan.closed([fill(1, "BUY", 65, 100) | bad])
    with pytest.raises(dhan.BrokerError):
        dhan.closed(["text"])


# ---- talking to the test server
def test_only_the_test_server_and_no_real_address():
    code = pathlib.Path(dhan.__file__).read_text("utf-8")
    assert dhan.TEST_SERVER == "https://sandbox.dhan.co/v2" and "api.dhan.co" not in code and code.count("https://") == 1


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
    monkeypatch.setattr(dhan.requests, "request", request); monkeypatch.setattr(dhan, "_kept", {}); return box


def test_the_trade_book_is_asked_once_for_many_pages(server):
    server.rows = [fill(1, "BUY", 1, 100)]
    assert dhan.sandbox(["o1"]) == dhan.sandbox(["o1"]) == server.rows and dhan.sandbox(["o9"]) == [] and len(server.calls) == 1
    how, url, k = server.calls[0]
    assert (how, url, k["headers"]["client-id"], k["allow_redirects"]) == ("get", "https://sandbox.dhan.co/v2/trades", "42", False)


@pytest.mark.parametrize("status,rows,why", [(401, [], "token"), (403, [], "token"), (500, [], "status 500"), (200, {"x": 1}, "not a list"), (200, {"status": "failure", "data": []}, "failure"), (200, ["x"], "not a list")])
def test_every_kind_of_trouble_is_named_and_not_asked_again_at_once(server, status, rows, why):
    server.status, server.rows = status, rows
    for _ in range(3):
        with pytest.raises(dhan.BrokerError, match=why):
            dhan.sandbox(["o1"])
    assert len(server.calls) == 1


@pytest.mark.parametrize("tok", ["", "bad token\nX: y", "quote\u201dquote", "short"])
def test_a_token_that_cannot_be_one_is_never_sent(server, monkeypatch, tok):
    monkeypatch.setenv("DHAN_SANDBOX_TOKEN", tok)
    with pytest.raises(dhan.BrokerError, match="token"):
        dhan.sandbox(["o1"])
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
    v = begin(day); assert v["trades"] == [] and v["broker"]["kind"] == "sample" and not v["sandbox"]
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
    assert begin(day, "sandbox")["hisaab"]["trades"] == 0
    server.rows += [fill(903, "BUY", 1, 100), fill(904, "SELL", 1, 40)]; dhan._kept.clear()
    assert day("/api/sync")["view"]["hisaab"]["trades"] == 0
    v = day("/api/order")["view"]; assert v["hisaab"]["trades"] == 1 and v["hisaab"]["losses"] == 0 and v["trades"][0]["result"] == 0
    dhan._kept.clear(); assert day("/api/sync")["view"]["hisaab"]["trades"] == 1


def test_an_empty_reply_does_not_make_old_trades_new_again(day, server):
    begin(day, "sandbox", losses="3"); server.price = 60; day("/api/order"); kept = server.rows
    for rows in ([], kept, [], kept):
        server.rows = list(rows); dhan._kept.clear(); v = day("/api/sync")["view"]
    assert v["hisaab"]["trades"] == 1 and v["hisaab"]["result"] == -40 and v["state"] == "watching"


def test_several_new_trades_at_once_are_all_counted(day, server):
    begin(day, "sandbox", losses="5"); server.price = 60; real = dhan.closed
    server.status = 200; dhan_closed = lambda rows: ([{"id": f"x{i}", "name": "N", "result": -10 * i} for i in (1, 2, 3)], 0, 0)
    web.dhan.closed = dhan_closed
    try:
        v = day("/api/sync")["view"]
    finally:
        web.dhan.closed = real
    assert v["hisaab"]["losses"] == 3 and v["hisaab"]["result"] == -60


def test_trouble_is_shown_and_nothing_is_lost(day, server):
    begin(day, "sandbox"); server.price = 60; day("/api/order"); server.status = 500; dhan._kept.clear()
    v = day("/api/sync")["view"]; assert v["broker"]["trouble"] == "quiet" and v["hisaab"]["result"] == -40
    server.status = 200; dhan._kept.clear(); assert day("/api/sync")["view"]["broker"]["trouble"] == ""
    server.status = 401; dhan._kept.clear(); assert day("/api/sync")["view"]["broker"]["trouble"] == "token"


def test_a_refused_sell_is_tried_again(day, server):
    begin(day, "sandbox"); server.refuse = 1; assert day("/api/order")["view"]["hisaab"]["trades"] == 1
    server.refuse = 9
    with pytest.raises(ValueError, match="test order nahi liya"):
        day("/api/order")
    server.refuse = 0; assert day("/api/order")["view"]["hisaab"]["trades"] == 2      # a half order left behind is never mixed with mine


def test_no_test_orders_before_the_promise_or_after_the_lock(day, server):
    day("/api/state", broker="sandbox")
    with pytest.raises(ValueError):
        day("/api/order", broker="sandbox")
    begin(day, "sandbox", losses="1"); server.price = 60; assert day("/api/order")["view"]["state"] == "locked"
    server.calls.clear()
    with pytest.raises(ValueError):
        day("/api/order")
    assert server.calls == [] and all(u.startswith("https://sandbox.dhan.co/v2/") for _, u, _ in server.calls)


def test_the_sample_has_no_orders_and_ends(day):
    begin(day, losses="90")
    with pytest.raises(ValueError):
        day("/api/order")
    for _ in range(web.SAMPLE_ENDS + 3):
        v = day("/api/sync")["view"]
    assert v["hisaab"]["trades"] == web.SAMPLE_ENDS and v["broker"]["ended"] is True


def test_the_token_never_reaches_the_page(day, server):
    r = begin(day, "sandbox"); out = json.dumps(day("/api/sync"))
    assert dhan.token() not in out and dhan.token() not in json.dumps(r) and r["sandbox"] is True
