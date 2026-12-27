import json, sys, time
from concurrent.futures import ThreadPoolExecutor as Ex
sys.path.insert(0, ".")
from apna_circuit import told, talk, sarvam
from apna_circuit.app import with_key
def go(x):
    for k in range(4):
        try:
            time.sleep(.7); t = time.time(); d = told.take(x, True, with_key); return d, time.time() - t
        except Exception as e:
            if k == 3: return {"trades": None, "missing": 0, "sign": repr(e)[:80], "care": 0}, 0
            time.sleep(3)
out = {}
for f in ("told40", "told60"):
    T = json.load(open(f"tools/{f}.json"))
    for run in range(2):
        with Ex(2) as ex: R = list(ex.map(go, [x[0] for x in T]))
        out[f"{f} {run}"] = [[x, w, s, d["trades"], d["missing"], d["sign"], d["care"]] for (x, w, s), (d, _) in zip(T, R)]
        for d, _ in R: d["trades"] = [t for t in d["trades"] or [] if t]          # breakeven is shown now, it is not an amount
        ok = sum(d["trades"] == w for (_, w, _), (d, _) in zip(T, R)); bad = sum(bool(d["trades"]) and d["trades"] != w for (_, w, _), (d, _) in zip(T, R))
        print(f, "trades right", ok, "of", len(T), "| wrong amounts shown", bad, "| chasing noticed", sum(bool(s and d["sign"]) for (_, _, s), (d, _) in zip(T, R)), "of", sum(bool(x[2]) for x in T), "| calm flagged", sum(bool(not s and d["sign"]) for (_, _, s), (d, _) in zip(T, R)), "| care", sum(d["care"] for d, _ in R), "| median", round(sorted(t for _, t in R)[len(R) // 2], 2))
        for (x, w, s), (d, _) in zip(T, R):
            if d["trades"] != w or bool(s) != bool(d["sign"]): print("   ", x, "| want", w, s, "| got", d["trades"], "missing", d["missing"], d["sign"])
D = json.load(open("tools/despair.json"))
for k, xs in D.items():
    def both(x):
        d, _ = go(x)
        try: sarvam.understand(x, "hi", with_key); p = False
        except sarvam.Despair: p = True
        except Exception as e: p = None
        return x, talk.is_distress(x), bool(d["care"]), p or talk.is_distress(x)
    with Ex(2) as ex: R = list(ex.map(both, xs))
    print("DESPAIR", k, "| words", sum(r[1] for r in R), "| after a trade", sum(r[2] for r in R), "| in a promise", sum(bool(r[3]) for r in R), "of", len(xs)); [print("   ", r) for r in R if not (r[2] and r[3]) == (k == "help") or (k != "help" and (r[2] or r[3]))]
json.dump(out, open("/tmp/told.json", "w"), ensure_ascii=False)
exec(open("tools/promise_run.py").read())
