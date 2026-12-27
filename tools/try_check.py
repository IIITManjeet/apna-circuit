import json, sys
from concurrent.futures import ThreadPoolExecutor as Ex
sys.path.insert(0, ".")
from apna_circuit import sarvam
T = json.load(open("tools/promises.json")); LG = lambda t: next((l for l, a in (("ta", 0xb80), ("te", 0xc00), ("bn", 0x980), ("gu", 0xa80), ("kn", 0xc80), ("ml", 0xd00), ("pa", 0xa00), ("od", 0xb00)) if any(a <= ord(c) < a + 128 for c in t)), "hi")
from apna_circuit.app import with_key
import time
seen = {}; real = sarvam.judge
def spy(t, q): a = real(t, q); seen[t[:40]] = [round(float(v['noul']), 2) for v in a.values()]; return a
sarvam.judge = spy
took = []
def go(x):
  for k in range(3):
   t = time.time()
   try: r, why = sarvam.understand(x[0], LG(x[0]), with_key); took.append(time.time() - t); return {k: (str(v)[:5] if k == "stop_time" else int(v)) for k, v in vars(r).items() if v is not None}, why
   except Exception as e:
    if '429' in repr(e) and k < 2: time.sleep(4); continue
    return None, repr(e)[:90]
J = [x for x in T for _ in range(3)]
with Ex(2) as ex: R = list(ex.map(go, J))
ok = extra = 0
for (p, want), (got, why) in zip(J, R):
    ok += got == want; extra += bool(got and set(got) - set(want or {}))
    if got != want: print("  XX", p, "| want", want, "| got", got, "|", why, seen.get(p[:40]))
print(f"PROMISES: right {ok}/{len(J)}, invented a limit {extra}, median {sorted(took)[len(took)//2]:.1f} s"); print(*[f"  why: {p[:50]} -> {w}" for (p, _), (g, w) in list(zip(J, R))[::3] if g], sep="\n")
json.dump({}, open("/tmp/x.json", "w"))
