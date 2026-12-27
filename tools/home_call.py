"""Records the short example call on the home page:  python tools/home_call.py OUT_DIR
One voice is the trader, the other is the app. Each line is heard back by Saaras."""
import base64, difflib, re, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from apna_circuit import sarvam

LINES = {
    "en": [("shubh", "If I take two losses, I will stop. Because this is my family's money."), ("ishita", "That was you, this morning. What has changed now?"),
           ("shubh", "Just one more trade."), ("ishita", "This morning, you said: this is my family's money. Trading is closed for today. See you tomorrow.")],
    "hi": [("shubh", "अगर दो लॉस हुए, तो ट्रेडिंग बंद। क्योंकि यह घर का पैसा है।"), ("ishita", "यह आप ही थे, आज सुबह। अब क्या बदल गया?"),
           ("shubh", "बस एक और ट्रेड।"), ("ishita", "आज सुबह आपने कहा था: यह घर का पैसा है। आज के लिए ट्रेडिंग बंद है। कल मिलते हैं।")],
}
if __name__ == "__main__":
    out = Path(sys.argv[1]); out.mkdir(parents=True, exist_ok=True); plain = lambda t: re.sub(r"[^\w]+", "", t.lower())
    for lang, lines in LINES.items():
        for i, (who, text) in enumerate(lines):
            data = base64.b64decode(sarvam.speak_b64(text, lang, sarvam.VOICES[who])); (out / f"{lang}-{i}.mp3").write_bytes(data)
            try: back = sarvam.hear_bytes(data, "voice.mp3")
            except sarvam.SarvamError as e: back = f"not heard back: {e}"
            print(lang, i, len(data), round(difflib.SequenceMatcher(None, plain(text), plain(back)).ratio(), 2), "|", back)
