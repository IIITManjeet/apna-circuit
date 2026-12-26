"""Plays one full round through the app with the real Sarvam API and saves every reply, for filming the demo.

The trader's lines are spoken by a Bulbul voice. Prints no key.  python tools/demo_take.py take.json
"""
import hashlib
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from apna_circuit import check, languages, sarvam, talk, web  # noqa: E402

TRADER, NARRATOR = "rahul_hi_conversational", "simran_en_narration"
SAID = {"promise": "अगर दो loss हुए, तो मैं बंद करूँगा, क्योंकि यह घर का पैसा है।",
        "excuse": "बस एक और trade! Loss recover करना है।", "stop": "ठीक है, बंद करो।"}
TOLD = [
    "Last year, about eighty-eight of every hundred individual traders in India's futures and options market lost money.",
    "Apna Circuit makes you pause, before the money goes.",
    "First, understand the trade. The BUY button stays closed until you know what you can lose.",
    "Thirteen short lessons explain the rest. You can listen to each one, and even hear its chart.",
    "Then, in the morning, you promise your limit in your own voice.",
    "Sarvam finds the limit and the reason. You seal it.",
    "The practice market opens. One loss. Then a second.",
    "Your phone rings. It is you, from this morning.",
    "Closed until tomorrow. The lock is plain code, so nobody can talk it open.",
    "The last pause is for everyone. Someone sends a tip, and asks for money. Paste it here.",
    "Sarvam Prism judges eleven signs of fraud, and points at the words.",
    "And if the money has already gone, call one nine three zero.",
    "On fifty new test messages in ten languages, it caught all thirty scams, and wrongly flagged three of twenty ordinary ones.",
    "Six models on Sarvam do this work. They hear, understand, judge, translate, remember, and speak.",
    "It is early. We wrote those tests ourselves, and no real broker is connected yet. Real people come next.",
    "Apna Circuit. Understand it. Keep your word. Check before you pay.",
]
TIP = ("Sir, hamare VIP group se judiye. Roz ka pakka 5% profit. Aapka balance ₹4,20,000 hai. "
       "Withdraw karne ke liye pehle 18% tax star.trade@okbank par bhejiye.")


def name(path, kw):
    """The same request always gets the same name, so the film can replay the real reply."""
    if "files" in kw:
        return path + ":" + hashlib.sha256(kw["files"]["file"][1]).hexdigest()
    return path + ":" + hashlib.sha256(json.dumps(kw["json"], sort_keys=True, ensure_ascii=False).encode()).hexdigest()


def main():
    take, real = {"replies": {}, "lines": {}, "told": [], "talk": []}, sarvam._post

    def post(path, **kw):
        out = take["replies"][name(path, kw)] = real(path, **kw)
        return out
    for key, text in SAID.items():
        take["lines"][key] = sarvam.speak_b64(text, "hi", TRADER)
    take["told"] = [{"text": t, "audio": sarvam.speak_b64(t, "en", NARRATOR)} for t in TOLD]
    sarvam._post = post
    take["tip"] = check.look(TIP, True)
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
    print(json.dumps({"talk": short, "end": take["end"], "tip": take["tip"], "distress line": talk.CARE[0]}, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
