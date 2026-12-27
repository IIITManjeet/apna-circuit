import json, sys, time
from concurrent.futures import ThreadPoolExecutor as Ex
sys.path.insert(0, ".")
from apna_circuit import told, sarvam
from apna_circuit.app import with_key
raw = {}
real = told.judge
def spy(text, q): a = real(text, q); raw[text] = {k: round(float(v["noul"]), 2) for k, v in a.items()}; return a
told.judge = spy
names = ["tune", "test"]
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
# spoken, end to end: Bulbul says it, Saaras hears it
import base64, random
T = json.load(open("tools/test.json")); lang = lambda t: next((l for l, a, b in (("ta", "\u0b80", "\u0bff"), ("te", "\u0c00", "\u0c7f"), ("bn", "\u0980", "\u09ff"), ("gu", "\u0a80", "\u0aff"), ("pa", "\u0a00", "\u0a7f"), ("mr", "\u0900", "\u097f") if "तोटा" in t else ("hi", "\u0900", "\u097f")) if any(a <= c <= b for c in t)), "en")
S = [x for x in T if any(ord(c) > 0x900 for c in x[0])] + [x for x in T if x[0].split()[0] in ("Lost", "Made", "I'm", "Fifteen", "Next", "Got")]
def spoken(x):
    a = base64.b64decode(sarvam.speak_b64(x[0], lang(x[0]), sarvam.VOICES[random.choice(list(sarvam.VOICES))])); t = time.time(); h = sarvam.hear_bytes(a, "v.mp3"); return h, told.take(h, True, with_key), time.time() - t
with Ex(3) as ex: R = list(ex.map(spoken, S))
good = 0
for x, (h, r, s) in zip(S, R):
    a = sorted(r["trades"]) == sorted(x[1]); b = bool(r["sign"]) == bool(x[2]); good += a and b
    print("  ok" if a and b else "  XX spoken", x[0], "| heard", h, "|", r["trades"], r["missing"], r["sign"])
print(f"spoken: all right {good}/{len(S)}, median {sorted(s for *_, s in R)[len(R)//2]:.1f} s from the end of speech")
