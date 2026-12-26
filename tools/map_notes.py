"""Places the marked notes on a flat map by their real vectors, for the picture on the landing page.

Run it with SARVAM_API_KEY set:  python tools/map_notes.py
"""
import base64
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from apna_circuit import notes  # noqa: E402

source = (Path(__file__).parent / "bench_notes.py").read_text(encoding="utf-8")
MARKED = eval(source[source.index("MARKED = [") + 9:source.index("]\n", source.index("MARKED = [")) + 1])  # our own file
out = []
for _, text in MARKED:
    kind, packed = notes.understand(text)
    out.append({"kind": kind, "text": text, "v": [(b ^ 128) - 128 for b in base64.b64decode(packed)]})
print(json.dumps(out, ensure_ascii=False))
