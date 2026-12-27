import base64, hashlib, json, sys
sys.path.insert(0, ".")
from apna_circuit import sarvam, web
ME = "rahul_hi_conversational"
LINES = {"promise": "अगर दो loss हुए, तो मैं बंद करूँगा, क्योंकि यह घर का पैसा है।", "chase": "अब बड़ा lot लेकर सब recover करता हूँ।", "stop": "ठीक है, बंद करो।"}
TOLD = {"n1": "सुबह के नौ बजे हैं। Market खुलने से पहले, मैं ज़ोर से एक वादा करता हूँ।", "n2": "Sarvam ने मेरी limit भी समझी, और वजह भी।", "n3": "अब trade करता हूँ। यह dummy broker है, पैसा नकली है।", "n4": "पहला loss! मैंने कुछ लिखा नहीं, फिर भी app ने खुद गिन लिया।",
        "n5": "पर मैं कहाँ रुकने वाला था! एक और trade।", "n6": "दूसरा loss। और तभी, फोन बजा।", "n7": "Apna Circuit. अगले गलत trade से पहले, आपकी अपनी आवाज़।"}
out = {"lines": {}, "told": {}, "heard": {}, "replies": {}, "steps": []}
for k, t in LINES.items(): out["lines"][k] = sarvam.speak_b64(t, "hi", ME)
for k, t in TOLD.items(): out["told"][k] = sarvam.speak_b64(t, "hi", ME)
real = sarvam._post
def key(path, kw): return path + ":" + hashlib.sha256(json.dumps(kw["json"], sort_keys=True, ensure_ascii=False).encode()).hexdigest()
def post(path, **kw):
    r = real(path, **kw)
    if "json" in kw: out["replies"][key(path, kw)] = r
    return r
sarvam._post = post
state, orders = None, []
def go(do, line=None, **q):
    global state
    req = {"do": do, "real": True, "broker": "dummy", "live": True, "state": state, "fills": orders, "q": q}
    if line: req |= {"audio": out["lines"][line], "kind": "audio/mpeg"}
    r = web.run(req, "film"); state = r["state"]; d = r["result"] or {}
    if line: out["heard"][line] = d.get("said") or d.get("text")
    out["steps"].append([do, {k: v for k, v in d.items() if k not in ("audio", "vector")}, r["view"]["state"]]); print(do, line, json.dumps({k: v for k, v in d.items() if k not in ("audio", "vector", "work")}, ensure_ascii=False, default=str)[:400]); return r
def trade(n, a, b):
    for i, (s, p) in enumerate((("BUY", a), ("SELL", b))): orders.append({"id": f"{n}{i}", "symbol": "NIFTY CALL", "side": s, "qty": 65, "price": p, "at": f"2026-12-27 10:0{n}:{i}0"})
go("/api/promise", "promise", lang="hi", voice="ishita"); go("/api/confirm"); trade(1, 120, 110); go("/api/sync"); r = go("/api/say", "chase"); go("/api/pause", sign=r["result"].get("sign") or "recover"); trade(2, 118, 108); go("/api/sync"); go("/api/pick"); go("/api/answer", "stop")
json.dump(out, open("/tmp/take3.json", "w"), ensure_ascii=False)
for k in out["told"]: print(k, "heard back:", sarvam.hear_bytes(base64.b64decode(out["told"][k]), "x.mp3"))
