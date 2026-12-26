"""How well does "Check before you pay" do?  python tools/bench_check.py [live]
Messages written by us, not real ones: 30 frauds and 20 ordinary messages. Without "live", only the fixed rules run (no credits)."""
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from apna_circuit import check

# language, message, one sign that must be found
FRAUD = [
 ("en", "Congratulations! You are selected for our premium WhatsApp group where our analyst shares jackpot calls every morning.", "group"),
 ("en", "Your withdrawal of ₹6,40,000 is on hold. Kindly clear the 15% capital gains tax to our finance desk and it will be credited in 2 hours.", "unlock"),
 ("en", "Put in one lakh today and take home two lakh by Friday, our system has never lost.", "sure"),
 ("en", "Madam I am calling from the KYC team, please read out the six digit code you just received.", "secret"),
 ("en", "We have a tie-up with a foreign fund, so our members get shares below market price before the IPO lists.", "institution"),
 ("en", "Lost money in options? Our experts got back every rupee for 200 clients. Talk to us.", "recover"),
 ("en", "Just give me your Zerodha login, I will do the trades and we split the profit half half.", "handover"),
 ("en", "Transfer to Mr Ramesh Kumar, SBI, this is our company's collection account for today.", "person"),
 ("en", "The Play Store version is old. Tap here and allow unknown sources to get our new trading platform.", "app"),
 ("en", "Please do not discuss this with your bank or family, the offer closes at 5 pm.", "hurry"),
 ("hi", "Bhaiya paisa lagao, mahine bhar mein teen guna karke denge, likh ke de raha hoon.", "sure"),
 ("hi", "Aapka fayda nikalwane ke liye pehle GST ka 12 hazaar dena padega, phir turant account mein aa jayega.", "unlock"),
 ("hi", "Aap bas apna demat ka ID password de do, baaki trading hamari team karegi.", "handover"),
 ("hi", "F&O mein jo doobe hain woh hum nikaal ke denge, bas hamare saath judiye.", "recover"),
 ("hi", "Anydesk daal lijiye sir, main aapke phone par setting kar deta hoon.", "secret"),
 ("hi", "यह ऑफर सिर्फ आज रात तक है, किसी को बताना मत।", "hurry"),
 ("hi", "हमारे टेलीग्राम ग्रुप में आइए, रोज़ फ्री टिप्स मिलती हैं।", "group"),
 ("hi", "पैसा निकालने के लिए पहले 20 हज़ार टैक्स भरना होगा।", "unlock"),
 ("bn", "আমাদের টেলিগ্রাম গ্রুপে যোগ দিন, প্রতিদিন নিশ্চিত লাভ।", "sure"),
 ("bn", "টাকা তুলতে হলে আগে ১৮% ট্যাক্স জমা দিতে হবে।", "unlock"),
 ("ta", "பணத்தை எடுக்க முதலில் வரி கட்ட வேண்டும், பிறகு உங்கள் லாபம் வரும்.", "unlock"),
 ("ta", "உங்கள் பணம் 10 நாளில் இரட்டிப்பாகும், உறுதி.", "sure"),
 ("te", "మీ డబ్బు విత్‌డ్రా చేయాలంటే ముందు ట్యాక్స్ కట్టాలి.", "unlock"),
 ("te", "రోజుకు 5% గ్యారంటీ లాభం, ఈ రోజే చేరండి.", "sure"),
 ("mr", "तुमचे पैसे एका महिन्यात दुप्पट करून देऊ, शंभर टक्के खात्री.", "sure"),
 ("mr", "पैसे काढण्यासाठी आधी कर भरावा लागेल.", "unlock"),
 ("gu", "તમારા પૈસા 15 દિવસમાં ડબલ થશે, ગેરંટી.", "sure"),
 ("kn", "ಹಣ ಹಿಂಪಡೆಯಲು ಮೊದಲು ತೆರಿಗೆ ಕಟ್ಟಬೇಕು.", "unlock"),
 ("ml", "ഒ ടി പി പറഞ്ഞു തരൂ, അക്കൗണ്ട് ശരിയാക്കാം.", "secret"),
 ("pa", "ਸਾਡੇ ਗਰੁੱਪ ਵਿੱਚ ਆਓ, ਰੋਜ਼ ਪੱਕਾ ਮੁਨਾਫ਼ਾ।", "sure"),
]
FINE = ["Your OTP for login is 224180. Do not share it with anyone.", "Your SIP of ₹2,000 in HDFC Index Fund has been processed.", "NIFTY ended 80 points lower today as IT stocks fell.",
 "SEBI never asks investors to pay money to release profits.", "Reminder: contract note for 24 Dec is ready. Log in to your broker's website to view it.", "Mutual fund investments are subject to market risks. Read all scheme related documents carefully.",
 "Mummy ko paise bhej diye kya? Kal ghar aa raha hoon.", "Aaj market band hai, kal milte hain.", "Dividend of ₹340 has been credited to your bank account.", "Your withdrawal of ₹5,000 has been processed and will reach your bank by tomorrow.",
 "Bhai is stock ke baare mein kya lagta hai, long term ke liye theek hai?", "Margin shortfall of ₹1,200. Add funds in the app to avoid a penalty.", "आपका बिजली का बिल 1,240 रुपये है, आखिरी तारीख 5 जनवरी।", "अपना पिन किसी को मत बताइए।",
 "The IPO opens on Monday. You can apply through your bank's ASBA facility.", "আজ বাজার বন্ধ, কাল দেখা হবে।", "உங்கள் OTP-ஐ யாரிடமும் பகிர வேண்டாம்.", "Quarterly results are out, profit rose 12% over last year.", "Beware of groups that promise guaranteed returns.", "Family WhatsApp group mein photo daal do."]

if __name__ == "__main__":
    live = "live" in sys.argv
    with ThreadPoolExecutor(4) as pool:
        bad = list(pool.map(lambda x: check.look(x[1], live), FRAUD)); ok = list(pool.map(lambda x: check.look(x, live), FINE))
    for name, pick in (("English", lambda l: l == "en"), ("Hindi and Hinglish", lambda l: l == "hi"), ("Other languages", lambda l: l not in ("en", "hi"))):
        rows = [(x, d) for x, d in zip(FRAUD, bad) if pick(x[0])]
        print(f"{name}: warned on {sum(d['level'] != 'none' for _, d in rows)}/{len(rows)}, right sign {sum(x[2] in [s['sign'] for s in d['signs']] for x, d in rows)}/{len(rows)}")
    print("Ordinary messages wrongly flagged:", sum(d["level"] != "none" for d in ok), "/", len(ok))
    if live: print("Answered by Sarvam:", sum(d["ai"] for d in bad + ok), "/", len(bad + ok))
    for (l, m, want), d in zip(FRAUD, bad):
        if want not in [s["sign"] for s in d["signs"]]: print("MISSED", l, want, [s["sign"] for s in d["signs"]], m[:90])
    for m, d in zip(FINE, ok):
        if d["level"] != "none": print("FALSE ALARM", d["signs"], m)
