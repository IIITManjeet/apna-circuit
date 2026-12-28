"""Five longer messages through the real checker, to see which sentence it points at. At most 10 Sarvam calls."""
import sys, time
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from apna_circuit import check
for m in ["Namaste ji. Main ek broking company se hoon. Aapka 4 lakh ka fayda taiyaar hai. Uske liye bas 9 hazaar GST clearance dena hoga.",
          "Good evening. Hope your family is well. Our seniors buy with a qualified buyer's allocation. You get in below the market rate.",
          "ভালো আছেন? আমাদের চ্যানেলে প্রতিদিন শেয়ারের নাম দিই। আপনার মোবাইলে যে কোড এসেছে সেটা বলুন।",
          "உங்கள் பழைய நஷ்டத்தை மீட்டுத் தருகிறோம். எங்கள் மேலாளர் கணக்கில் பணம் போடுங்கள்.",
          "Hi, your contract note for today is ready. Log in to the app to view it. Thank you for investing with us."]:
    start = time.time(); d = check.look(m, True)
    print(d["level"], "ai" if d["ai"] else "RULES ONLY", round(time.time() - start, 2), "s", [(s["sign"], s["words"]) for s in d["signs"]])
    start = time.time(); check.look(m.upper() + " 🚀", True); print("   again:", round((time.time() - start) * 1000, 2), "ms")
