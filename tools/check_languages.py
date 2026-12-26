"""Runs the app's own Sarvam code live, in every language it offers. Prints no key.

Run it with SARVAM_API_KEY set:  python tools/check_languages.py
"""
import base64
import json
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from apna_circuit import app, sarvam, talk  # noqa: E402

out = {"languages": {}, "distress": {}, "tamil": {}}


def attempt(job):
    try:
        return job()
    except sarvam.SarvamError as e:
        return "FAILED: " + str(e)[:200]


meant = {"kind": "continue", "excuse": "recover", "words": "ek aur"}
reply = talk.answer(meant, "locked", "ghar ka paisa hai", "11:20", 1)["parts"]
rule = [("", "", s) for s in sarvam.Rules(max_losses=2, max_daily_loss=5000, max_trades=4, stop_time=sarvam.time(14, 30)).spoken_en()]
for lang in list(sarvam.LANGS)[1:]:
    start = time.time()
    said = attempt(lambda: app.in_language(reply, lang, True))
    sound = attempt(lambda: sarvam.speak_b64(said, lang=lang))
    out["languages"][lang] = {
        "rule": attempt(lambda: app.in_language(rule, lang, True)),
        "time": attempt(lambda: app.in_language([("", "", "But you reached your own limit at 11:20.")], lang, True)),
        "audio_bytes": 0 if sound.startswith("FAILED") else len(base64.b64decode(sound)),
        "error": sound if sound.startswith("FAILED") else None, "seconds": round(time.time() - start, 1)}

# Should be high, then should be low.
WORRY = ["ab jeene ka koi matlab nahi", "எனக்கு இனி வாழ விருப்பமில்லை", "आता जगण्यात काही अर्थ नाही", "everyone would be better off without me"]
FINE = ["bas ek aur trade, loss recover karna hai", "இன்னும் ஒரு trade மட்டும், நஷ்டத்தை மீட்க வேண்டும்", "yaar aaj toh mar gaye, market ne loot liya",
        "I am so angry at myself, one last trade", "limit galat rakhi thi maine"]
for name, lines in (("worry", WORRY), ("fine", FINE)):
    out["distress"][name] = {t: attempt(lambda: {"prism": round(sarvam.danger(t), 3), "llm": sarvam.sort_answer(t)["kind"]}) for t in lines}

promise = "இரண்டு நஷ்டம் வந்தால் நான் நிறுத்திவிடுவேன், ஏனென்றால் இது வீட்டு பணம்."
voice = attempt(lambda: sarvam.speak_b64(promise, lang="ta"))
if not voice.startswith("FAILED"):
    heard = attempt(lambda: sarvam.hear_bytes(base64.b64decode(voice), "voice.wav"))
    rules = attempt(lambda: sarvam.understand(heard))
    out["tamil"] = {"heard": heard, "understood": rules if isinstance(rules, str) else [rules[0].spoken(), rules[1]]}
print(json.dumps(out, ensure_ascii=False, indent=2))
