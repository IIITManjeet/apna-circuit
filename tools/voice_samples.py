"""One short sample of each voice in the profile:  python tools/voice_samples.py OUT_DIR"""
import base64, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from apna_circuit import sarvam
SAY = {"hi": "नमस्ते। सुबह आपने एक वादा किया था। अब क्या बदल गया?", "en": "Hello. You made a promise this morning. What has changed now?"}
if __name__ == "__main__":
    out = Path(sys.argv[1]); out.mkdir(parents=True, exist_ok=True)
    for name, speaker in sarvam.VOICES.items():
        for lang, text in SAY.items():
            data = base64.b64decode(sarvam.speak_b64(text, lang, speaker)); (out / f"voice-{name}-{lang}.mp3").write_bytes(data)
            print(name, lang, len(data), sarvam.hear_bytes(data, "voice.mp3"))
