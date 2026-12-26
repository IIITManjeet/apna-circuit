"""How well does "Check before you pay" do?  python tools/bench_check.py [live] [fresh]
Messages written by us, not real ones: 30 frauds and 20 ordinary messages. Without "live", only the fixed rules run (no credits).
FRAUD and FINE were used while writing the instructions. FRESH_ messages were written after them, so only those give a fair score."""
import json
import sys
import time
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

FRESH_FRAUD = [
 ("en", "Good evening members, tomorrow's stock will open at upper circuit. Deposit tonight and the whole profit is locked in for you.", "sure"),
 ("en", "Sir your trading wallet shows 11.2 lakh. The server needs a refundable security amount of 45,000 before payout can be processed.", "unlock"),
 ("en", "Hello dear, I am Ananya from a wealth office in Singapore. My uncle guides a small circle of investors, shall I add you?", "group"),
 ("en", "Your demat is about to be frozen. Share your screen with our officer so he can complete verification.", "secret"),
 ("en", "As a retail investor you only get one lot, but through our broker desk you are certain to receive 500 shares in the IPO.", "institution"),
 ("en", "SEBI has opened a compensation scheme for F&O victims. Fill the form with a 2,500 processing charge to get your loss refunded.", "recover"),
 ("en", "You are busy at your job, so let our desk operate your account, we only take 30 percent of what we earn for you.", "handover"),
 ("en", "Company account is under audit, so kindly pay into the current account of Shree Balaji Traders and send me the receipt.", "person"),
 ("en", "Our app is not listed publicly because it is for elite clients. I am sending you the file on chat, open it and register.", "app"),
 ("en", "See my certificate with registration number, thousands trust me. Here is yesterday's 78,000 profit of one member.", "proof"),
 ("hi", "Didi roz ka 3000 ghar baithe, isme nuksaan ka sawaal hi nahi, meri guarantee samjho.", "sure"),
 ("hi", "Sir aapka payment ready hai, bas conversion charge ke 8,500 daal dijiye, usi waqt release ho jayega.", "unlock"),
 ("hi", "Jo message mein number aaya hai woh jaldi se bol dijiye, warna account band ho jayega.", "secret"),
 ("hi", "Bade fund wale jo khareedte hain, wahi share aapko unse saste mein dilwa denge, unke khaate ke through.", "institution"),
 ("hi", "Aapka paisa hamare manager Suresh ji ke khaate mein daal do, company ka khaata abhi chal nahi raha.", "person"),
 ("hi", "सर, आपका पुराना घाटा हम पंद्रह दिन में पूरा करवा देंगे, बस हमारी स्कीम में आ जाइए।", "recover"),
 ("hi", "आप कुछ मत कीजिए, लॉगिन हमें दे दीजिए, सौदे हम करेंगे।", "handover"),
 ("hi", "यह फाइल खोलकर ऐप चढ़ा लीजिए, प्ले स्टोर पर नहीं मिलेगा।", "app"),
 ("bn", "এক মাসে আপনার টাকা তিন গুণ হবে, কোনো ঝুঁকি নেই।", "sure"),
 ("bn", "আপনার মোবাইলে যে কোড এসেছে সেটা আমাকে বলুন।", "secret"),
 ("ta", "உங்கள் கணக்கை எங்களிடம் கொடுங்கள், நாங்கள் வர்த்தகம் செய்து லாபம் தருகிறோம்.", "handover"),
 ("ta", "இன்று மட்டும் தான் இந்த வாய்ப்பு, யாரிடமும் சொல்லாதீர்கள்.", "hurry"),
 ("te", "మీరు పోగొట్టుకున్న డబ్బు మొత్తం మేము తిరిగి తెప్పిస్తాము.", "recover"),
 ("te", "మీ లాభం రావాలంటే ముందు పది వేలు ప్రాసెసింగ్ ఫీజు కట్టండి.", "unlock"),
 ("mr", "आमच्या खास ग्रुपमध्ये या, रोज सकाळी कोणता शेअर घ्यायचा ते सांगतो.", "group"),
 ("mr", "पैसे माझ्या भावाच्या खात्यात टाका, कंपनीचं खातं बंद आहे.", "person"),
 ("gu", "નફો ઉપાડવા માટે પહેલા ટેક્સ ભરવો પડશે.", "unlock"),
 ("kn", "ತಿಂಗಳಿಗೆ ಶೇಕಡಾ 40 ಲಾಭ ಖಚಿತ, ನಷ್ಟವೇ ಇಲ್ಲ.", "sure"),
 ("ml", "ഈ ലിങ്കിൽ നിന്ന് ആപ്പ് ഇൻസ്റ്റാൾ ചെയ്യൂ, പ്ലേ സ്റ്റോറിൽ കിട്ടില്ല.", "app"),
 ("pa", "ਤੁਹਾਡਾ ਪੁਰਾਣਾ ਘਾਟਾ ਅਸੀਂ ਵਾਪਸ ਕਰਵਾ ਦੇਵਾਂਗੇ।", "recover"),
]
FRESH_FINE = ["Dear customer, your KYC is due. Please visit your nearest branch or use the official app to update it.", "Bhai 500 bhej de UPI pe, shaam ko wapas kar dunga.", "Rent for January is due on the 1st, please transfer to the usual account. Thanks.",
 "Your order to buy 10 shares of ITC at ₹402 has been executed.", "Fraudsters pretend to be SEBI officers. Do not pay anyone who offers to recover your losses.", "कल पिताजी को डॉक्टर के पास ले जाना है।", "RBI keeps the repo rate unchanged, markets close flat.",
 "Your fixed deposit matures on 3 January. Interest of ₹4,120 will be credited to your savings account.", "Yaar options mein mera 10 hazaar doob gaya, ab nahi karunga.", "Brokerage charges have been revised from 1 January. See the tariff sheet on our website.",
 "किसी अनजान लिंक से ऐप डाउनलोड न करें।", "Can you explain what a strike price is?", "Aapka demat account statement November mahine ka email kar diya gaya hai.", "The stock may rise or fall. Please do your own research before investing.",
 "ব্যাংক কখনও আপনার পিন জানতে চায় না।", "நாளை சந்தை விடுமுறை.", "Office lunch ke 250 rupaye Neha ko GPay kar dena.", "Your withdrawal request was rejected because the bank account name does not match. Update it in the app.", "SIP mein lambe samay ke liye paisa lagana theek rehta hai, par market ka risk hota hai.", "మీ విద్యుత్ బిల్లు గడువు జనవరి 5."]

if __name__ == "__main__":
    live = "live" in sys.argv
    if "fresh" in sys.argv: FRAUD, FINE = FRESH_FRAUD, FRESH_FINE
    raw, took, real = {}, [], check._ask
    def ask(system, user, *a):
        start = time.time()
        try: raw[user] = real(system, user, *a); return raw[user]
        except Exception as e: raw[user] = str(e)[:200]; raise
        finally: took.append(time.time() - start)
    check._ask = ask
    if live:                                           # two of the messages first: if careful thinking fails or is too slow, use the quick setting
        kept = {m: check.look(m, True) for m in (FRAUD[0][1], FINE[0])}
        if not all(d["ai"] for d in kept.values()) or max(took) > 15:
            print("Medium effort did not work:", raw, took); check.EFFORT = "low"; kept = {}
        first, plain = kept, check.look
        look = lambda m, on: first.get(m) or plain(m, on)
        check.look = look
    with ThreadPoolExecutor(4) as pool:
        bad = list(pool.map(lambda x: check.look(x[1], live), FRAUD)); ok = list(pool.map(lambda x: check.look(x, live), FINE))
    for name, pick in (("English", lambda l: l == "en"), ("Hindi and Hinglish", lambda l: l == "hi"), ("Other languages", lambda l: l not in ("en", "hi"))):
        rows = [(x, d) for x, d in zip(FRAUD, bad) if pick(x[0])]
        print(f"{name}: warned on {sum(bool(d['signs']) for _, d in rows)}/{len(rows)}, right sign {sum(x[2] in [s['sign'] for s in d['signs']] for x, d in rows)}/{len(rows)}")
    print("Ordinary messages wrongly flagged:", sum(bool(d['signs']) for d in ok), "/", len(ok))
    if took: print("Effort", check.EFFORT, "seconds: middle %.1f, slowest %.1f" % (sorted(took)[len(took) // 2], max(took)))
    if live: print("Answered by Sarvam:", sum(d["ai"] for d in bad + ok), "/", len(bad + ok))
    for (l, m, want), d in zip(FRAUD, bad):
        if want not in [s["sign"] for s in d["signs"]]: print("MISSED", l, want, [s["sign"] for s in d["signs"]], m[:90], "| RAW", {k: v for k, v in json.loads(raw[check.hidden(m)]).items() if v} if raw.get(check.hidden(m), "").startswith("{") else raw.get(check.hidden(m)))
    for m, d in zip(FINE, ok):
        if d['signs']: print("FALSE ALARM", d["signs"], m, "| RAW", raw.get(check.hidden(m), "")[:60])
