import json, sys
from concurrent.futures import ThreadPoolExecutor as Ex
sys.path.insert(0, ".")
from apna_circuit import sarvam
T = json.load(open("tools/promises.json")); LG = lambda t: next((l for l, a in (("ta", 0xb80), ("te", 0xc00), ("bn", 0x980), ("gu", 0xa80), ("kn", 0xc80), ("ml", 0xd00), ("pa", 0xa00), ("od", 0xb00)) if any(a <= ord(c) < a + 128 for c in t)), "hi")
def go(x):
    try: r, why = sarvam.understand(x[0], LG(x[0])); return {k: (str(v)[:5] if k == "stop_time" else int(v)) for k, v in vars(r).items() if v is not None}, why
    except Exception as e: return None, repr(e)[:90]
J = [x for x in T for _ in range(3)]
with Ex(3) as ex: R = list(ex.map(go, J))
ok = extra = 0
for (p, want), (got, why) in zip(J, R):
    ok += got == want; extra += bool(got and set(got) - set(want or {}))
    if got != want: print("  XX", p, "| want", want, "| got", got, "|", why)
print(f"PROMISES: right {ok}/{len(J)}, invented a limit {extra}"); print(*[f"  why: {p[:50]} -> {w}" for (p, _), (g, w) in list(zip(J, R))[::3] if g], sep="\n")
json.dump({}, open("/tmp/x.json", "w"))
