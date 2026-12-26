"""The whole path on real Sarvam: read each made-up screenshot, then check it."""
import base64, sys, time
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parents[1]))
from apna_circuit import check, sarvam
for f in sorted(Path(__file__).with_name("shots").glob("*.jpg")):
    t = time.time(); text = sarvam.read_picture(f.read_bytes()); a = time.time() - t; d = check.look(text, True)
    print(f.stem, "| read", round(a, 1), "s, all", round(time.time() - t, 1), "s |", d["level"], "| ai", d["ai"], "|", [(s["sign"], s["words"]) for s in d["signs"]])
