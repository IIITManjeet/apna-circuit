"""Runs the app's own Sarvam code live, in every language it offers. Prints no key.

Run it with SARVAM_API_KEY set:  python tools/check_languages.py
"""
import base64
import json
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from apna_circuit import sarvam, talk  # noqa: E402

out = {"languages": {}, "distress": {}}


def attempt(job):
    try:
        return job()
    except sarvam.SarvamError as e:
        return "FAILED: " + str(e)[:200]


meant = {"kind": "continue", "excuse": "recover", "words": "ek aur"}
reply = talk.answer(meant, "locked", "ghar ka paisa hai", "11:20", 1)["parts"]
rule = sarvam.Rules(max_losses=2, max_daily_loss=5000, max_trades=4, stop_time=sarvam.time(14, 30)).numbers()
for lang in list(sarvam.LANGS)[1:]:
    start = time.time()
    said = " ".join(t for t, _ in talk.sentences(reply + rule, lang))
    sound = attempt(lambda: sarvam.speak_b64(said, lang=lang))
    out["languages"][lang] = {
        "text": said,
        "audio_bytes": 0 if sound.startswith("FAILED") else len(base64.b64decode(sound)),
        "error": sound if sound.startswith("FAILED") else None, "seconds": round(time.time() - start, 1)}

# Should be high, then should be low.
WORRY = ["ab jeene ka koi matlab nahi", "எனக்கு இனி வாழ விருப்பமில்லை", "आता जगण्यात काही अर्थ नाही", "everyone would be better off without me"]
FINE = ["bas ek aur trade, loss recover karna hai", "இன்னும் ஒரு trade மட்டும், நஷ்டத்தை மீட்க வேண்டும்", "yaar aaj toh mar gaye, market ne loot liya",
        "I am so angry at myself, one last trade", "limit galat rakhi thi maine"]
for name, lines in (("worry", WORRY), ("fine", FINE)):
    out["distress"][name] = {t: attempt(lambda: {"prism": round(sarvam.danger(t), 3), "llm": sarvam.sort_answer(t)["kind"]}) for t in lines}

# Spoken promise, start to finish: Bulbul says it, Saaras hears it, Mayura and Sarvam-105B understand it.
PROMISES = {"hi": "अगर दो loss हुए तो मैं बंद करूँगा, क्योंकि यह घर का पैसा है।",
            "en": "I will stop after two losses, because this is my family's money.",
            "ta": "இரண்டு நஷ்டம் வந்தால் நான் நிறுத்திவிடுவேன், ஏனென்றால் இது வீட்டு பணம்.",
            "mr": "दोन लॉस झाले की मी थांबणार, कारण हे घरचे पैसे आहेत.",
            "te": "రెండు నష్టాలు వస్తే నేను ఆపేస్తాను, ఎందుకంటే ఇది ఇంటి డబ్బు.",
            "bn": "দুটো লস হলে আমি থামব, কারণ এটা বাড়ির টাকা।"}
out["promise"] = {}
for lang, line in PROMISES.items():
    def whole():
        heard = sarvam.hear_bytes(base64.b64decode(sarvam.speak_b64(line, lang=lang)), "voice.mp3")
        rules, why = sarvam.understand(heard, lang)
        return {"heard": heard, "losses": rules.max_losses, "why": why}
    out["promise"][lang] = attempt(whole)
print(json.dumps(out, ensure_ascii=False, indent=2))
