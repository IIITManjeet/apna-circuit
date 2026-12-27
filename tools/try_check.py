import json, sys, time
from concurrent.futures import ThreadPoolExecutor as Ex
sys.path.insert(0, ".")
from apna_circuit import told, sarvam
from apna_circuit.app import with_key
raw = {}
real = told.judge
def spy(text, q): a = real(text, q); raw[text] = {k: round(float(v["noul"]), 2) for k, v in a.items()}; return a
told.judge = spy
names = sys.argv[1:] or ["tune"]
for name in names:
    T = json.load(open(f"tools/{name}.json")); ok = sg = 0; hits = [0, 0]; falses = [0, 0]; t0 = time.time(); took = []
    def go(x):
        t = time.time(); r = told.take(x[0], True, with_key); took.append(time.time() - t); return r
    with Ex(3) as ex: R = list(ex.map(go, T))
    for (text, want, sign), r in zip(T, R):
        a = r["trades"] == want or sorted(r["trades"]) == sorted(want); b = bool(r["sign"]) == bool(sign); ok += a
        (hits if sign else falses)[1] += 1; (hits if sign else falses)[0] += bool(r["sign"])
        if not a or not b or r["care"]: print("  XX" if not a else "  sign", text, "| want", want, sign, "| got", r["trades"], "missing", r["missing"], r["sign"], "care", r["care"], raw.get(r["text"]))
        else: print("  ok", text[:40], raw.get(r["text"]))
    print(f"{name}: trades right {ok}/{len(T)}, warning signs caught {hits[0]}/{hits[1]}, calm ones flagged {falses[0]}/{falses[1]}, median {sorted(took)[len(took)//2]:.1f} s, vectors {sum(bool(r['vector']) for r in R)}")
json.dump({}, open("/tmp/x.json", "w"))
