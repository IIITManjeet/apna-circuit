"""Asks Sarvam about our marked messages once and keeps every raw reply, so trying new scoring costs nothing.
  python tools/record_fraud.py OUT.json prism:FRAUD+FINE think:FRESH ...      sets are in tools/bench_check.py
A reply already in tools/fraud_replies.json or OUT.json is never asked for again."""
import hashlib, json, sys, time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent), str(HERE)]
import bench_check as b
from apna_circuit import check, sarvam

QUESTIONS = check.QUESTIONS
THINK = (HERE / "think_prompt.txt").read_text("utf-8")

def prism(text): return sarvam._post("/v2/systemone", json={"model": "sarvam-prism", "state": text, "questions": QUESTIONS})
def think(text): return sarvam._post("/v1/chat/completions", json={"model": "sarvam-105b", "reasoning_effort": "high", "max_tokens": 4000, "temperature": 0.2,
                                     "messages": [{"role": "system", "content": THINK}, {"role": "user", "content": text}]})
WAYS = {"prism": (prism, json.dumps(QUESTIONS, sort_keys=True)), "think": (think, THINK)}
def key(way, text): return hashlib.sha256((way + WAYS[way][1] + text).encode()).hexdigest()[:24]
def messages(name): return [x[1] if isinstance(x, tuple) else x for part in name.split("+") for x in ({"FRESH": b.FRESH_FRAUD + b.FRESH_FINE, "FINAL": b.FINAL_FRAUD + b.FINAL_FINE}.get(part) or getattr(b, part))]
def saved(*paths):
    got = {}
    for p in paths:
        if Path(p).is_file(): got.update(json.loads(Path(p).read_text("utf-8")))
    return got

if __name__ == "__main__":
    out = Path(sys.argv[1]); have = saved(HERE / "fraud_replies.json", out); jobs = []
    for spec in sys.argv[2:]:
        way, name = spec.split(":"); jobs += [(way, check.hidden(m)) for m in messages(name) if key(way, check.hidden(m)) not in have]
    if len(jobs) > 160: sys.exit("Too many calls for one run")
    def one(job):
        way, text = job; start = time.time()
        try: r = WAYS[way][0](text)
        except Exception as e: return job, {"error": str(e)[:300]}
        return job, {"reply": r, "seconds": round(time.time() - start, 2)}
    first = one(jobs[0]); print("first:", str(first[1])[:600])
    done = [first] + ([] if "error" in first[1] else list(ThreadPoolExecutor(5).map(one, jobs[1:])))
    new = {key(*j): {"way": j[0], "text": j[1], **r} for j, r in done if "error" not in r}
    out.write_text(json.dumps(new, ensure_ascii=False, indent=0)); bad = [r["error"] for _, r in done if "error" in r]
    print("asked", len(done), "saved", len(new), "errors", len(bad), bad[:2])
    for way in {j[0] for j, _ in done}:
        rs = [r for j, r in done if j[0] == way and "error" not in r]
        if rs: print(way, "input", sum(r["reply"]["usage"].get("input_tokens") or r["reply"]["usage"].get("prompt_tokens", 0) for r in rs), "output", sum(r["reply"]["usage"].get("completion_tokens", 0) or 0 for r in rs), "slowest", max(r["seconds"] for r in rs), "middle", sorted(r["seconds"] for r in rs)[len(rs)//2], "usage example", rs[-1]["reply"]["usage"])
