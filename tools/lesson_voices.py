"""Reads every lesson aloud with Bulbul, once, so listening costs nobody any credits:
  python tools/lesson_voices.py OUT_DIR [fixes]   makes one mp3 for each part of each lesson, and parts.json
Hinglish is turned into Devanagari first (Sarvam transliteration), because the voice reads that better.
Where it got a word wrong, tools/lesson_voices_hi.json has the right one. With "fixes", only those parts are recorded.
Each recording is then heard back by Saaras, and the ones that do not match are printed."""
import base64, difflib, json, re, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
HERE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(HERE))
from apna_circuit import sarvam

FIX = json.loads((HERE / "tools" / "lesson_voices_hi.json").read_text("utf-8"))
JS = """const fs=require('fs');const u=globalThis;let src=fs.readFileSync('apna_circuit/static/library.js','utf8')+fs.readFileSync('apna_circuit/static/figures.js','utf8');
const {LESSONS,SEEN}=new Function(src+';return {LESSONS,SEEN}')();const g=(x,k)=>typeof x==='string'?x:x[k];const out={};
for(const l of LESSONS)for(const k of ['e','h']){const a=l.flip?[l.no,l.yes]:[l.yes,l.no];out[l.id+'-'+(k==='e'?'en':'hi')]=[g(l.t,k)+'.',g(SEEN[l.id],k),...l.p.map(x=>g(x,k)),`${g(l.q,k)} ${g(a[0],k)}. ${k==='e'?'Or':'Ya'}: ${g(a[1],k)}.`]}
console.log(JSON.stringify(out))"""

def parts() -> dict:
    return json.loads(subprocess.run(["node", "-e", JS], cwd=HERE, capture_output=True, text=True, check=True).stdout)

def devanagari(text: str) -> str:
    return sarvam._pick(sarvam._post("/transliterate", json={"input": text, "source_language_code": "hi-IN", "target_language_code": "hi-IN", "numerals_format": "international"}), "transliterated_text")

def plain(t: str) -> str:
    return re.sub(r"[^\w]+", "", t.lower())

def one(job):
    name, i, text, out = job
    lang = name[-2:]
    try:
        said = FIX.get(f"{name}-{i}") or devanagari(text) if lang == "hi" else text
        data = base64.b64decode(sarvam.speak_b64(said, lang))
        (out / f"{name}-{i}.mp3").write_bytes(data)
        back = sarvam.hear_bytes(data, "voice.mp3")
        return name, i, text, said, back, round(difflib.SequenceMatcher(None, plain(said), plain(back)).ratio(), 2)
    except Exception as e:
        return name, i, text, "", f"FAILED {type(e).__name__}: {str(e)[:200]}", 0

if __name__ == "__main__":
    out = Path(sys.argv[1]); out.mkdir(parents=True, exist_ok=True)
    jobs = [(n, i, t, out) for n, ts in parts().items() for i, t in enumerate(ts) if sys.argv[2:] != ["fixes"] or f"{n}-{i}" in FIX]
    with ThreadPoolExecutor(4) as pool: done = list(pool.map(one, jobs))
    (out / "parts.json").write_text(json.dumps(done, ensure_ascii=False, indent=1))
    print(len(done), "parts,", sum(not d[3] for d in done), "failed")
    for d in done:
        if d[5] < .8: print(d)
