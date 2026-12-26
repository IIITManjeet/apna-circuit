"""Checks the notes with the real Sarvam API: is the right pattern found, and do similar notes land close together?

Run it with SARVAM_API_KEY set:  python tools/bench_notes.py
"""
import base64
import json
import statistics
import sys
import time
from itertools import combinations
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from apna_circuit import news, notes, sarvam  # noqa: E402

MARKED = [
    ("chase", "2 loss ke baad gussa aa gaya, wapas laane ke liye double lot le liya"), ("chase", "Wanted my money back after the first loss, so I kept trading"),
    ("chase", "इழந்த பணத்தை மீட்க உடனே இன்னொரு டிரேட் எடுத்தேன்".replace("इ", "இ")), ("chase", "पहिला लॉस झाल्यावर तो भरून काढण्यासाठी लगेच दुसरा ट्रेड घेतला"),
    ("no_exit", "stop loss nahi lagaya tha, sochta raha wapas aayega"), ("no_exit", "I moved my stop-loss lower because I hoped it would turn"), ("no_exit", "స్టాప్ లాస్ పెట్టలేదు, తిరిగి వస్తుందని ఆశతో పట్టుకున్నాను"),
    ("tip", "Telegram group ke tip par bina dekhe khareed liya"), ("tip", "A friend told me this stock option will double, so I bought it"), ("tip", "ইউটিউবের ভিডিও দেখে ট্রেড নিয়েছিলাম"),
    ("time", "expiry ke din option liya aur premium pighal gaya"), ("time", "NIFTY did not move all week and my call lost half its value"), ("time", "એક્સપાયરી સુધી રાખ્યો અને પ્રીમિયમ ઝીરો થઈ ગયું"),
    ("fomo", "market bhaag raha tha, miss na ho jaye isliye upar se khareed liya"), ("fomo", "It was already up 40% and I jumped in late"),
    ("too_big", "saara paisa ek hi trade mein laga diya"), ("too_big", "I took ten lots when my account can handle one"),
    ("averaging", "gir raha tha toh aur khareed ke average kiya"), ("averaging", "Kept adding to my losing position to lower the average"),
    ("not_understood", "mujhe pata hi nahi tha ki put kya hota hai"), ("not_understood", "I sold an option without knowing the loss could be so large"),
    ("too_many", "bore ho raha tha, din mein 14 trade kar diye"), ("too_many", "Too many small trades today, charges ate everything"),
]
vectors = [[(b ^ 128) - 128 for b in base64.b64decode(notes.pack(v))] for v in sarvam.embed([f"task: sentence similarity | query: {t}" for _, t in MARKED])]


def near(a, b):
    return sum(x * y for x, y in zip(a, b)) / (sum(x * x for x in a) * sum(y * y for y in b)) ** .5


same, other, table = [], [], []
for (i, (k, a)), (j, (m, b)) in combinations(enumerate(MARKED), 2):
    s = near(vectors[i], vectors[j])
    (same if k == m else other).append(s)
    table.append((round(s, 3), k == m, a, b))
first = 0
for i, (k, _) in enumerate(MARKED):
    best = max((j for j in range(len(MARKED)) if j != i), key=lambda j: near(vectors[i], vectors[j]))
    first += MARKED[best][0] == k
out = {"vector length": len(vectors[0]), "same mistake": {"median": round(statistics.median(same), 3), "lowest": round(min(same), 3)},
       "different mistake": {"median": round(statistics.median(other), 3), "highest": round(max(other), 3)}, "closest note is the same mistake": f"{first} of {len(MARKED)}", "limits": {}}
for cut in [x / 100 for x in range(50, 98, 3)]:
    out["limits"][cut] = {"found": sum(s >= cut for s in same), "of": len(same), "wrong": sum(s >= cut for s in other), "of ": len(other)}
wrong = [[t, k, got] for k, t in MARKED if (got := notes.sort_note(t)) != k]
out["pattern right"] = f"{len(MARKED) - len(wrong)} of {len(MARKED)}"
out["pattern wrong"] = wrong
out["highest wrong pairs"] = [r for r in sorted(table, reverse=True) if not r[1]][:6]
from apna_circuit.app import with_key  # noqa: E402

start = time.perf_counter()
notes.take(MARKED[0][1], True, with_key)
out["whole note, seconds"] = round(time.perf_counter() - start, 2)
out["news"] = [[x["from"], x["day"], x["title"][:90], x["link"][:90]] for x in news.latest()]
print(json.dumps(out, ensure_ascii=False, indent=1))
