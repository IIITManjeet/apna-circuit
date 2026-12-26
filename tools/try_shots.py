"""How fast and how well Sarvam reads chat screenshots. The pictures are made up."""
import json, os, sys, time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import requests
B = "https://api.sarvam.ai/doc-ai/v1/job/"; H = {"api-subscription-key": os.environ["SARVAM_API_KEY"]}
def read(f):
    t = time.time(); r = requests.post(B + "parse", headers=H, files={"file": (f.name, f.read_bytes(), "image/jpeg")}, data={"output_format": "md", "auto_orient": "false"}, timeout=40)
    out = {"name": f.stem, "sent": round(time.time() - t, 2), "code": r.status_code}
    if not r.ok: return {**out, "error": r.text[:300]}
    job = r.json()["job_id"]; n = 0
    while time.time() - t < 90:
        time.sleep(.7); n += 1; s = requests.get(B + job + "/status", headers=H, timeout=20)
        if s.ok and s.json()["status"] in ("completed", "partially_completed", "failed", "rejected"): break
    out |= {"done": round(time.time() - t, 2), "polls": n, "status": s.json()}
    d = requests.get(B + job + "/results", headers=H, timeout=20); out |= {"all": round(time.time() - t, 2), "result": d.json() if d.ok else d.text[:300]}
    return out
shots = sorted(Path(__file__).with_name("shots").glob("*.jpg"))
one = [read(shots[0])]; 
with ThreadPoolExecutor(5) as p: many = list(p.map(read, shots[1:]))
json.dump(one + many, open(sys.argv[1], "w"), ensure_ascii=False, indent=1)
for x in one + many:
    print(x["name"], x["code"], "sent", x["sent"], "all", x.get("all"), x.get("error", ""))
    try:
        for g in x["result"]["documents"][0]["pages"]:
            for b in g["blocks"]: print("   ", b.get("layout_tag"), "|", b.get("text"))
    except Exception as e: print("   shape:", type(e).__name__, str(x.get("result"))[:400])
