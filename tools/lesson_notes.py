"""Records only the "Also know" note at the end of a lesson:  python tools/lesson_notes.py OUT_DIR
The Hinglish notes are written in Devanagari here, because the voice reads that better. Each is heard back by Saaras."""
import base64, difflib, json, re, subprocess, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(HERE))
from apna_circuit import sarvam

HINDI = {
    "ways": "यह भी जानिए। फ़्यूचर्स और बेचे हुए ऑप्शन में लगाए पैसे से ज़्यादा डूब सकता है। खरीदे हुए ऑप्शन में पूरा पैसा। खराब साल में इंडेक्स फ़ंड भी आधा या उससे ज़्यादा गिर सकता है।",
    "expiry": "यह भी जानिए। किसी एक शेयर के ऑप्शन अलग हैं। एक्सपायरी पर शेयर का दाम स्ट्राइक के पार हो, कॉल में ऊपर या पुट में नीचे, तो पूरे कॉन्ट्रैक्ट के दाम पर असली शेयर लेने या देने पड़ते हैं, चाहे कुल मिलाकर लॉस ही हो। यह प्रीमियम से बहुत ज़्यादा, लाखों में हो सकता है। एक्सपायरी वीक से पहले बंद कीजिए, या ब्रोकर से पूछिए।",
    "spread": "यह भी जानिए। यह तभी सही है जब दोनों ऑप्शन बराबर क्वांटिटी के हों। ज़्यादा बेचा और कम खरीदा, तो लॉस की ऐसी सीमा नहीं रहती।",
    "orders": "यह भी जानिए। ऑप्शन में एन एस ई सिर्फ़ लिमिट वाला स्टॉप-लॉस लेता है। इसलिए तेज़ गिरावट में बड़ा खतरा यह है कि वह लगे ही नहीं। देख लीजिए कि आप सच में बाहर हैं।",
}
JS = "const fs=require('fs');const L=new Function(fs.readFileSync('apna_circuit/static/library.js','utf8')+';return LESSONS')();console.log(JSON.stringify(Object.fromEntries(L.filter(l=>l.more).map(l=>[l.id,l.more.e]))))"

if __name__ == "__main__":
    out = Path(sys.argv[1]); out.mkdir(parents=True, exist_ok=True)
    english = json.loads(subprocess.run(["node", "-e", JS], cwd=HERE, capture_output=True, text=True, check=True).stdout)
    assert set(english) == set(HINDI)
    plain = lambda t: re.sub(r"[^\w]+", "", t.lower())
    for name, text in [(f"{k}-en", "Also know. " + v) for k, v in english.items()] + [(f"{k}-hi", v) for k, v in HINDI.items()]:
        data = base64.b64decode(sarvam.speak_b64(text, name[-2:])); (out / f"{name}.mp3").write_bytes(data)
        try: back = sarvam.hear_bytes(data, "voice.mp3")
        except sarvam.SarvamError as e: back = f"not heard back: {e}"
        print(name, len(text), round(difflib.SequenceMatcher(None, plain(text), plain(back)).ratio(), 2), "|", back)
