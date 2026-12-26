"""Plays one full round through the app with the real Sarvam API and saves every reply, for filming the demo.

The trader's lines are spoken by a Bulbul voice. Prints no key.  python tools/demo_take.py take.json
"""
import base64
import hashlib
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from apna_circuit import languages, sarvam, talk, web  # noqa: E402

TRADER, NARRATOR = "rahul_hi_conversational", "simran_en_narration"
SAID = {"promise": "अगर दो loss हुए, तो मैं बंद करूँगा, क्योंकि यह घर का पैसा है।",
        "excuse": "बस एक और trade! Loss recover करना है।", "stop": "ठीक है, बंद करो।"}
TOLD = [
    "Every morning, a trader sets a limit. Two losses, and I stop. By eleven o'clock, the limit is forgotten.",
    "This is Apna Circuit. In the morning, while you are calm, you say your promise in your own voice.",
    "Sarvam finds the limit, and the reason. You check it, and seal it.",
    "Then the market opens. This is a practice market, with pretend money. A trade, and the first loss.",
    "One more. The second loss. The limit is hit.",
    "And your phone rings. It is you, from this morning.",
    "Locked until tomorrow. There is no unlock button, and nothing you say on the call can change that.",
    "The same call can speak eleven languages.",
    "Five Sarvam models do the listening and the talking. Saaras hears you. Sarvam one oh five B finds your limit, and what your excuse means. "
    "Prism checks for signs of distress, and brings up a helpline. Mayura helps with other languages. And Bulbul speaks.",
    "But the lock is plain code. A.I. never decides.",
    "It is early. No real broker is connected yet, and we have not shown that it changes behaviour. Testing that with real traders comes next.",
    "Apna Circuit. Your limit, in your own voice.",
]


def name(path, kw):
    """The same request always gets the same name, so the film can replay the real reply."""
    if "files" in kw:
        return path + ":" + hashlib.sha256(kw["files"]["file"][1]).hexdigest()
    return path + ":" + hashlib.sha256(json.dumps(kw["json"], sort_keys=True, ensure_ascii=False).encode()).hexdigest()


def main():
    take, real = {"replies": {}, "lines": {}, "told": [], "asks": {}, "talk": []}, sarvam._post

    def post(path, **kw):
        out = take["replies"][name(path, kw)] = real(path, **kw)
        return out
    for key, text in SAID.items():
        take["lines"][key] = sarvam.speak_b64(text, "hi", TRADER)
    take["told"] = [{"text": t, "audio": sarvam.speak_b64(t, "en", NARRATOR)} for t in TOLD]
    take["asks"] = {lang: {"text": languages.LINES[lang][1], "audio": sarvam.speak_b64(languages.LINES[lang][1], lang)} for lang in languages.LINES}
    sarvam._post = post
    state = None

    def go(do, **req):
        nonlocal state
        q = req.pop("q", {})
        out = web.run({"do": "/api/" + do, "state": state, "q": q, **req}, "film")
        state = out["state"]
        return out
    sound = lambda key: {"audio": take["lines"][key], "kind": "audio/mpeg"}
    take["talk"].append(go("promise", **sound("promise"), q={"lang": "hi"})["result"])
    go("confirm")
    for _ in range(2):
        go("order", q={"symbol": "NIFTY CE", "side": "buy"}); go("drop", q={"symbol": "NIFTY CE"}); go("order", q={"symbol": "NIFTY CE", "side": "sell"})
    take["talk"].append(go("pick")["result"])
    for key in ("excuse", "stop"):
        take["talk"].append(go("answer", **sound(key))["result"])
    take["end"] = go("state")["view"]["state"]
    Path(sys.argv[1]).write_text(json.dumps(take, ensure_ascii=False))
    short = [{k: v for k, v in t.items() if k not in ("audio", "ask")} for t in take["talk"]]
    print(json.dumps({"talk": short, "end": take["end"], "distress line": talk.CARE[0]}, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
