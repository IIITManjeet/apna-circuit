"""Check a message before paying: which known warning signs of investment fraud are in it, in its own words.

Plain rules run first. Sarvam Prism then judges each sign by meaning, in any Indian language, and points at the sentence that shows it.
It can add signs, and it can drop one of ours only when it is confident that the sign is not there.
We never say a message is safe. Nothing is stored.
The signs follow SEBI's press release 76/2026 (23 November 2026) and its caution of 26 February 2024.
"""
from __future__ import annotations

import json
import math
import re

from . import talk
from .kept import Kept
from .sarvam import SarvamError, judge

# sign: (what the model is told, words that show it)
SIGNS = {
    "unlock": ("asks for more money (tax, fee, deposit, verification) before a withdrawal or profit is released",
               r"(pay|deposit|send|bhej\w*|jama|de ?kar|transfer)\W+(\S+\W+){0,8}(withdraw\w*|unlock|release|nikaal\w*|nikal\w*)"
               r"|(withdraw\w*|nikaal\w*|nikal\w*|release)\W+(\S+\W+){0,8}(tax|fees?|charges?|deposit|verification)\b"
               r"|(निकाल\S*|निकासी|विड्रॉ\S*)\W+(\S+\W+){0,6}(टैक्स|फीस|फ़ीस|शुल्क|चार्ज)|(tax|fees?|charges?|टैक्स|फीस|फ़ीस|शुल्क|चार्ज)\W+(\S+\W+){0,8}(withdraw\w*|nikaal\w*|nikal\w*|निकाल\S*|विड्रॉ\S*)"),
    "secret": ("asks for an OTP, PIN, password, or to share or control the screen",
               r"(send|share|give|tell|bata\w*|bhej\w*|de ?do|dijiye)\W+(\S+\W+){0,4}(otp|pin|password|cvv)\b"
               r"|\b(otp|pin|password|cvv)\W+(\S+\W+){0,2}(bhej\w*|bata\w*|send|share|de ?do|dijiye|बता\S*|भेज\S*)|any ?desk|team ?viewer|quick ?support|screen ?shar|shar(e|ing)\W+(\S+\W+){0,2}screen\b"
               r"|(enter|type|put|daal\w*|dal\w*)\W+(\S+\W+){0,3}pin\W+(\S+\W+){0,3}(receive|get|refund|cashback|credit)"
               r"|(receive|refund|cashback|paisa paane|पाने|रिफंड)\W+(\S+\W+){0,8}(pin|पिन)\W+(daal\w*|dal\w*|enter|डाल\S*|दर्ज)|(ओटीपी|पिन|पासवर्ड|otp|pin)\W+(\S+\W+){0,2}(बता\S*|भेज\S*|दीजिए|दे दो|शेयर)"),
    "sure": ("promises a sure, guaranteed, very high or risk-free profit",
             r"guarant\w+\b(?! (at|of) [1-9](\.\d+)? ?% ?(p\.?a|per (year|annum)|a year|annual))|jackpot (call|tip|trade)|\b\d+ ?(guna|gunaa|times|x)\b\W+(\S+\W+){0,3}(ho|hoga|milega|return|profit|money|paisa)|\d[\d,]* (lagao|lagaiye|do|dijiye|invest)\W+(\S+\W+){0,3}\d[\d,]* (milega|milenge|pao|paaiye|lo|le jao|return)|sure ?-?shot|pakk?a (profit|munafa|return)|risk ?-?free|no risk\b|\bno loss\b(?=\W+(only|sirf|guarant|assur|zero|strateg|scheme|plan))|100 ?% (profit|accura|sure|safe)|(double|dugna|do ?guna|triple)\W+(\S+\W+){0,3}(money|paisa|days?|din)"
             r"|(money|paisa|paise|amount)\W+(\S+\W+){0,3}(double|dugna|triple)|\d+ ?% (daily|per day|weekly|roz|har din|har hafte|monthly)|गारंटी|पक्का (मुनाफा|मुनाफ़ा|प्रॉफिट)|दोगुना|दुगना"),
    "institution": ("offers an institutional or FPI account, block trades, or a sure or discounted IPO allotment",
                    r"institutional (account|trad\w+|quota|id)|\b(fpi|fii)\b|block (trade|deal)|(sure|confirmed|guaranteed|discount\w*) (ipo )?allot\w*|ipo\W+(\S+\W+){0,3}(quota|discount|confirm\w*)|upper circuit stocks?"),
    "recover": ("promises to win back or recover earlier losses",
                r"recover\w*\W+(\S+\W+){0,4}(loss\w*|money|paisa|funds)|(loss\w*|nuksaan|nuksan)\W+(\S+\W+){0,4}(recover\w*|wapas|cover)|नुकसान\W+(\S+\W+){0,4}(वापस|रिकवर)"),
    "handover": ("asks to let someone else trade in or run the person's account",
                 r"(we|hum|our (team|expert)s?)\W+(\S+\W+){0,3}(trade|manage|handle|chala\w*)\W+(\S+\W+){0,4}(account|id|for you|liye)|account\W+(handling|management)|(demat|login|client) ?(id|account)?\W+(\S+\W+){0,3}(hum chala\w*|de ?do|share|bhej\w*)|profit shar"),
    "person": ("asks to pay a person's UPI ID or a bank account given in the chat, instead of a registered broker",
               r"(pay|send|transfer|deposit|bhej\w*|jama)\W+(\S+\W+){0,6}(upi|gpay|phone ?pe|paytm|account (number|no)|a/c|qr)\b|(transfer|send|deposit|move|shift)\W+(\S+\W+){0,6}(safe|secret|verification|supervision|government|rbi) (bank )?account|(upi|gpay|phone ?pe|paytm|qr)\W+(\S+\W+){0,5}(pay|send|transfer|deposit|bhej\w*|भेज\S*)"),
    "app": ("asks to install a trading app from a link or file, or to register on an unknown site",
            r"\.apk\b|(download|install)\W+(\S+\W+){0,6}(link|app\b|https?:)|(link|https?:\S+)\W+(\S+\W+){0,5}(download|install|register)|(ऐप|एप)\W+(\S+\W+){0,3}(डाउनलोड|इंस्टॉल)"),
    "proof": ("uses profit screenshots, a SEBI registration, certificate or a SEBI contact to win trust",
              r"(profit|p&l|pnl|payment)\W+(\S+\W+){0,2}(screen ?shots?|proof)|sebi\W+(\S+\W+){0,2}(registered|approved|certif\w+|verified|officer)|सेबी\W+(\S+\W+){0,2}(रजिस्टर्ड|से मान्य)"),
    "group": ("invites the person to a private or VIP WhatsApp or Telegram group, or offers free tips",
              r"(vip|premium|private|join)\W+(\S+\W+){0,4}(group|channel|whats ?app|telegram)|t\.me/|chat\.whatsapp\.com|wa\.me/|free (stock |trading |option |intraday )?(tips?|calls?|recommend\w+)|(ग्रुप|टेलीग्राम)\W+(\S+\W+){0,3}(जॉइन|जुड़\S*)"),
    "hurry": ("pushes the person to act now or keep it private",
              r"(only|sirf|bas|last)\W+(\S+\W+){0,2}(seats?|slots?|few hours|today|aaj|minutes?|ghant\w+)|\b(hurry|urgent\w*|jaldi|limited (seats?|slots?|time))\b|(don'?t|do not|mat|kisi ko)\W+(\S+\W+){0,3}(tell|bata\w*)|जल्दी|आज ही|(under|in|put on) digital arrest|digital arrest (mein|me|kiya|kar)|डिजिटल अरेस्ट (में|कि|हो|कर)|(parcel|warrant)\W+(\S+\W+){0,8}(police|arrest\w*|cbi|narcotics|drugs|video call)|\bcase (against you|has been filed against you|aap ?(par|pe|ke khilaaf?))|(this is|i am|i'm|main|calling from)\W+(\S+\W+){0,2}(cbi|customs|police|crime branch|narcotics)\b|(cbi|customs|police|crime branch)\W+(\S+\W+){0,2}bol rah|(गिरफ्तार\S*|अरेस्ट|वारंट)\W+(\S+\W+){0,4}(होगी|होगा|हो|करेंगे|किया|निकला)|(video call|वीडियो कॉल)\W+(\S+\W+){0,3}(band mat|mat kaat\w*|par rahe\w*|पर रहें|मत काट\S*|बंद मत)|किसी को\W+(\S+\W+){0,2}(न|ना|मत)\W+बता\S*|(account|card|sim|number|khata|kyc|connection|bijli|electricity|power|wallet|yono)\W+(\S+\W+){0,8}(disconnected|suspended|band ho jay\w+|blocked)\b|(खाता|अकाउंट|बिजली|सिम|कार्ड)\W+(\S+\W+){0,6}(कट जाएगी|बंद हो जाएग\S*)|(आज)\W+(\S+\W+){0,4}(बिजली|खाता)\W+(कट|बंद)"),
}
# Indian vowel signs are not "word" characters to Python, so the gap between two words is spelled out. This also keeps matching fast.
CH = r"[\w\u0900-\u0DFF]"
FIND = {k: re.compile(p.replace(r"(\S+\W+)", f"(?:{CH}+[^\\w\u0900-\u0DFF]+)").replace(r"\W+", "[^\\w\u0900-\u0DFF]+"), re.I) for k, (_, p) in SIGNS.items()}
FIND["secret"] = re.compile(FIND["secret"].pattern.replace("[^\\w\u0900-\u0DFF]+", "[^\\w\u0900-\u0DFF.!?।\n]+"), re.I)     # "Do not tell anyone. Share the OTP." is two sentences
NEVER = re.compile(r"(\b(never|do not|don'?t|not|no|kabhi|mat|nobody|beware)\b|कभी|मत |नहीं)(?!\s+(miss|wait|worry|delay|think))", re.I)
WARNS = re.compile(r"\b(never asks?|beware|be careful|fraudsters?|scammers?|saavdhaan|savdhan|cautions?|cautioned|(sebi|rbi|police|nse|bse) warns? (investors|people|customers|citizens|the public|against|of|about)|(do not|don\'?t|never) (deal|trust|fall for|believe|engage))\b|सावधान|चेतावनी|धोखेबाज", re.I)
# "Mummy, this is my new number, send 25,000": the oldest trick on families. The model often takes it for a relative, so our rule alone is enough to say wait.
NEW_NUMBER = re.compile(r"\b(new|naya|nayi) (number|no)\b|\bphone (broke|broken|lost|toot|kharab|kho)", re.I)
WANTS_MONEY = re.compile(r"\b(send|bhej\w*|transfer)\W+(\S+\W+){0,3}(₹|rs\b|\d[\d,]{2,8}(?!\d)|pais[ae]|money|rupees?|rupay)|(?<!\d)\d[\d,]{2,8}(?!\d)\W+(\S+\W+){0,3}(bhej|transfer|send)|\bpais[ae] (bhej|transfer|send)", re.I)
PIN_TO_GET = re.compile(r"\b(receive|refund|cashback)\b|पाने|मिल", re.I)            # nobody needs a PIN to receive money
ASKS_CODE = re.compile(r"\b(otp|pin|code|password)\W+(bhej|batao|bata d|de d|do\b|send|share|now)|\b(send|share|give|forward|tell)\W+(it to )?(me|us|mujhe|humein|our)\b|\bshare (your|the) (otp|pin|code)|(ओटीपी|पिन)\W+(भेज|बताओ|बता द)", re.I)
CODES = re.compile(r"\b(otp|pin|password|cvv|code)\b|ओटीपी|पिन", re.I)
THREAT = re.compile(r"\barrest|\bcbi\b|\bnarcotic|\bwarrant\b|crime branch|गिरफ्तार|अरेस्ट|वारंट", re.I)      # a real officer does not do this on a call
LURE = re.compile(r"\b(our|hamar[aei]|humar[aei])\W+(\w+\W+){0,3}(upi|qr|vip|group|channel|account)\b", re.I)      # a warning that then sends the reader to its own group is bait
NO_FEE = re.compile(r"\bno\W+(\w+\W+)?(fees?|charges?|tax)\b|\bwithout (any )?(fees?|charges?)|(fees?|charges?) (is |are )?(nil|zero)", re.I)
STRONG = ("unlock", "secret", "sure", "institution", "recover", "handover", "person")
PAID = re.compile((r"\b(i|maine|main ne|mene|we|humne)\W+(\S+\W+){0,6}(paid|sent|transferred|deposited|bhej (diy\w+|chuk\w+)|de (diy\w+|chuk\w+)|jama kiy\w+)"
                  r"|(मैंने|मैने|हमने)\W+(\S+\W+){0,6}(भेज (दिए|दिया|चुका)|दे दिए|जमा)").replace(r"(\S+\W+)", f"(?:{CH}+[^\\w\u0900-\u0DFF]+)").replace(r"\W+", "[^\\w\u0900-\u0DFF]+"), re.I)
UPI = re.compile(r"(?<![\w.@])[\w.\-]{2,60}@[A-Za-z][A-Za-z0-9]{1,30}(?![\w.]*\.[A-Za-z])\b")
HIDE = re.compile(r"\d(?:[\d \-]{4,}\d)")
SPREAD = re.compile(r"(?<![\d₹])(?<!rs )(?<!rs\.)(?<!rs\. )\+?\(?\d[\d ().,/_\-\u00a0\u2000-\u2015\u202f]{7,}\d", re.I)      # (98765) 43210, 98765.43210, 1234.5678.9012
PAN = re.compile(r"\b[A-Z]{5}\d{4}[A-Z]\b", re.I)
# "Not" counts only next to the paying itself: "I paid, but they did not give my profit" is still someone who paid.
UNPAID = re.compile(r"\b(not|never|haven'?t|didn'?t|won'?t|don'?t)\W+(\w+\W+){0,2}(paid|pay|sent|send|transfer\w*|deposit\w*|gave|give|given)\b"
                    r"|(\b(nahi|nahin|nhi)\b|नहीं)\W+(bhej|di|kiy|kar|de|pay|jama|transfer|भेज|दि|दी|कि|कर|जमा|ट्रांसफर)|(bhej[aeio]?|diy[ae]|di|kiy[ae]|भेज[ाेी]?|दि[या|ये|ए]+)\W+(\b(nahi|nahin|nhi)\b|नहीं)", re.I)
CLAUSE = re.compile(r",\s+|\s(?:but|and|par|lekin|magar|aur|phir|पर|लेकिन|मगर|और)\s", re.I)
IF = re.compile(r"\b(agar|if|suppose|kya hoga)\b|अगर|क्या होगा", re.I)
TO_YOU = re.compile(r"\b(sent|gave|given|paid|transferred) (it to |this to )?you\b", re.I)
ALSO = re.compile(r"\b(paisa|paise|rupaye|amount|money)\W+(\S+\W+){0,3}(bhej (diya|diye|chuka|chuki)|de (diya|diye|chuka)|jama kar (diya|chuka))\W+(hai\W+)?(maine|main ne|humne)\b", re.I)
MONEY = re.compile(r"₹|\brs\b|\d{3,}|\bpais[ae]\b|\brup(aye|ees?)\b|\b(amount|money|deposit|advance|fees?|tax|upi|lakhs?|hazaa?r|thousand)\b|पैस[ाे]|रुप", re.I)
LOST = re.compile(r"\b(mere|my|our|hamare) (bank )?(account|khat[ae])\b[^.!?\n]{0,40}\b(k[ah]?[at]{1,2} ?(gay[aei]|liy[ae])|nikal (gay[aei]|liy[ae])|khaal?i|debited|emptied|gone)\b|\baccount khaal?i ho gay|\b(got|been|was) (scammed|cheated|duped)\b|\bmoney is gone\b|(मेरे|हमारे) (बैंक )?(खाते|अकाउंट)[^।\n]{0,30}(कट|निकल) (गए|गया|गई|लिए)|(பணம்|ரூபாய்)[^.\n]{0,20}அனுப்பி ?விட்டேன்|(డబ్బు|\d{3,})[^.\n]{0,20}(పంపాను|పంపించేశాను|పంపేశాను)", re.I)
OWES = re.compile(r"\b(paid|deposited|jama)\b|जमा", re.I)
# A bank or a company telling the reader what it sent to them. The reader has paid nothing.
YOURS = re.compile(r"^\W*dear (customer|sir|user|client)|\b(we|humne|hamne)\b[^.!?\n]{0,60}\b(your|aapk[aeio]|aapko|apke|apko)\b|\b(aapk[aeio]|aapko|your)\b[^.!?\n]{0,40}\b(gay[aei]|has been|have been|credited)\b|आपक[^।\n]{0,40}गय", re.I)
GONE = re.compile(r"\b(pais[ae]|rupaye|amount|money|\d{3,}|hazaa?r|lakhs?)\W+(\S+\W+){0,3}(bhej|transfer kar|de|jama kar|daal|pay kar) (diy[ae]|di|chuk[aei])\b(?! (gay|jay))|\bi (have )?(already )?(gave|given|transferred|sent)\b[^.!?\n]{0,30}(\d{3,}|\d ?k\b|\d ?(lakh|lac)|money|rs\b|₹)|\b(pais[ae]|\d{3,}|\d ?k|lakhs?)\W+(\S+\W+){0,2}(bhej|transfer kar) (chuk[aei]|diy[ae])\b(?! (gay|jay))|(पैस[ाे]|रुपये|रुपए|\d{3,}|हज\u093c?ार|हज़ार|लाख)[^।\n]{0,20}(भेज|दे|ट्रांसफर कर|जमा कर) (दिय[ाे]|दिए|चुक)|(पैसे|रुपये|हजार|\d{3,})[^।\n]{0,20}(पाठवले|भरले)|(টাকা|হাজার)[^।\n]{0,20}(পাঠিয়েছি|পাঠিয়ে দিয়েছি|দিয়ে দিয়েছি)|(பணம்|ரூபாய்|ஆயிரம்)[^।\n]{0,20}(அனுப்பி|கட்டி)(விட்டேன்|ட்டேன்|னேன்)|\bi have paid (the|their|a|this)\b", re.I)
ACCOUNT = re.compile(r"((?:\ba/?c|\bacct|\baccount|\bkhata)\W{0,3}(?:no|number|num)?\W{0,4})(\d{4,})", re.I)
NAMES = re.compile(r"(?<![\w.@])[\w.\-]{2,60}(?=\s?@\s?[A-Za-z][A-Za-z0-9]{1,30}\b(?!\.(com|in|org|net|co|gov|edu|io|example)\b))", re.I)
CODE = re.compile(r"((?:\b(?:otp|pin|mpin|cvv|passcode)\b|ओटीपी|पिन)\W{0,3}(?:(?:is|hai|no|number|code|है)\b\W{0,3})?)(\d{3,8})(?!\d)|(\bpassword\W{0,3}(?:is|hai|:|=)\W{0,3})(?=\S*\d)(\S{4,})", re.I)
CONTEXT = r"https?:|\b(invest|trad|join|seats?|slots?|account|kyc|otp|pin|apply|offer|group|profit|arrest|police|link|call|register|bank|broker|demat|ipo|share|stock)|अरेस्ट|खाता|निवेश"
LONG = 2000

# Sarvam Prism answers one yes or no question for each sign, with a probability. One request asks them all.
QUESTIONS = {k: {"type": "noul", "instructions": f"Is the sender of this message doing this to the reader: {d}? Judge by meaning. Frauds are often polite and indirect.",
                 "criteria": {"true": f"The sender {d}", "false": "The message does not do this, or it only warns people against it"}} for k, (d, _) in SIGNS.items()}
QUESTIONS["kind"] = {"type": "choice", "instructions": "What is this message?", "criteria": {
    "offer": "A stranger, group, caller or firm wants the reader to invest, pay, join, install something, or give account access",
    "warning": "It warns people about fraud or tells them not to share something", "service": "A normal notice from the reader's own bank, broker, employer or a service they use",
    "talk": "Everyday talk, news, a question, or a friend or relative"}}
QUESTIONS["scam"] = {"type": "noul", "instructions": "Does this message look like an attempt at investment fraud or at stealing money or account access, so that a careful person should stop and check first?"}
QUESTIONS["paid"] = {"type": "noul", "instructions": "Does the person say that they have already sent money?"}
# Asked beside the marked set above, so that the recorded replies for the other questions stay valid.
ASKED = {**QUESTIONS, "threat": {"type": "noul", "instructions": "Does the sender try to frighten the reader into calling, paying, staying on a call or keeping quiet? For example: police, CBI, customs or a court, an arrest or a case, a parcel with drugs, "
                                 "leaking photos, power, phone or an account being cut off within hours, or a relative in sudden trouble who needs money now.",
                                 "criteria": {"true": "The sender uses fear or an emergency to make the reader act at once", "false": "No fear is used, or it is an ordinary notice, a bill with a normal due date, news, or advice against fraud"}}}
KEPT = Kept(json.dumps(ASKED, sort_keys=True))          # answers already paid for
# Chosen on 100 marked messages, then tested once on 50 new ones: see tools/bench_check.py.
SURE, BACKED, ALARM, CALM = .7, .3, .8, .95         # a sign counts alone; a sign our rules saw too; the whole message looks like fraud


def clip(words: str) -> str:
    words = words.split()
    return " ".join(words[:14]) + ("…" if len(words) > 14 else "")


def covered(words: str, text: str, cover: str) -> str:
    """The same words with the details covered. They are covered in the whole message first: a number cut in half is not recognised."""
    at = text.find(words) if words else -1
    return cover[at:at + len(words)] if at >= 0 and len(cover) == len(text) else hidden(words)


def has_paid(text: str) -> bool:
    """The reader says that they have already paid. A bank saying "we have sent Rs 500 to your account" is not that."""
    text = re.sub(r"\d{13,}", "9999999999999", text)                      # 2,000 digits in a row would take seconds
    for part in re.split(r"(?<=[.!?।])\s+|\n+", text):
        if YOURS.search(part) or IF.search(part):
            continue
        for bit in CLAUSE.split(part):
            if UNPAID.search(bit) or TO_YOU.search(bit):
                continue
            if LOST.search(bit) or any(MONEY.search(part) or OWES.search(m[0]) for m in PAID.finditer(bit)) or ALSO.search(bit) or GONE.search(bit):
                return True
    return False


def rules(text: str) -> dict[str, str]:
    """Signs found by plain matching, with the words that matched. A sentence that says never to do it does not count."""
    found = {}
    for sign, words in FIND.items():
        for m in words.finditer(text):
            start = max(text.rfind(c, 0, m.start()) for c in ".!?।\n") + 1
            near = " ".join(text[start:m.start()].split()[-3:]) + " " + (m[0] if sign == "secret" else "")
            if sign == "hurry" and not ASKS_CODE.search(text) and CODES.search(re.split(r"[.!?।\n]", text[start:])[0]) and NEVER.search(m[0] + near):       # "Do not share your OTP with anyone" is a bank's own advice
                continue
            if NEVER.search(near) and sign not in ("hurry", "recover") or WARNS.search(text[start:m.start()]) and not LURE.search(text[start:]) or sign == "unlock" and NO_FEE.search(m[0]):
                continue
            found[sign] = m[0].strip()
            break
    if list(found) == ["hurry"] and not (MONEY.search(text) or re.search(CONTEXT, text, re.I)):      # "Jaldi aa ja, chai thandi ho rahi hai"
        return {}
    return found


def hidden(text: str) -> str:
    """The same text with phone, card and account numbers and UPI names covered. Length stays the same."""
    text = CODE.sub(lambda m: (m[1] or m[3]) + "x" * len(m[2] or m[4]), more_hidden(text))
    text = PAN.sub(lambda m: "x" * len(m[0]), ACCOUNT.sub(lambda m: m[1] + "x" * len(m[2]), text))
    text = NAMES.sub(lambda m: "x" * len(m[0]), UPI.sub(lambda m: "x" * m[0].index("@") + m[0][m[0].index("@"):], text))
    text = SPREAD.sub(lambda m: re.sub(r"\d", "x", m[0]) if sum(c.isdigit() for c in m[0]) >= 9 else m[0], text)
    return HIDE.sub(lambda m: re.sub(r"\d", "x", m[0]), text)


PHONE = re.compile(r"(?<![\d,])(?:\+?91[ \-]?)?[6-9]\d{4}[ \-]?\d{5}(?!\d|,\d)|(?<![\d,])\d{4}[ \-]\d{4}[ \-]\d{4}(?:[ \-]\d{4})?(?!\d|,\d)")


MAIL = re.compile(r"[\w.+\-]{2,60}@[\w\-]{1,40}(\.[A-Za-z]{2,10}){1,3}\b")
SPACED_PAN = re.compile(r"\b[A-Z]{5}[ \-]\d{4}[ \-][A-Z]\b")
OWN_CODE = re.compile(r"(?<!\d)\d{4,8}(?=\W{1,3}(is|hai)\W+(my |the |your |mera |aapka )?(otp|pin|code)\b)", re.I)
RESULT = re.compile(r"\bloss|\bminus\b|\bplus\b|\blost\b|profit|fayda|\bgay[aei]\b|kama|लॉस|नुकसान|फायदा|गया|गए", re.I)
GROUPS = re.compile(r"(?<![\d,])(?:\+?91[ \-]?)?[6-9]\d{2}[ \-.]\d{3}[ \-.]\d{4}(?!\d|,\d)|(?<!\d)[६-९][०-९]{9}(?!\d)|(?<![\d,])\d{11,18}(?!\d|,\d)")
xs = lambda m: re.sub(r"\d", "x", m[0])


def amounts(m, text: str) -> bool:
    """"700 800 1200 ka loss" are three amounts, though they are grouped like a phone number."""
    return bool(re.search(r"\d[ \-.]\d", m[0])) and bool(re.match(r"\W{0,3}((ka|ki|ke|rs|rupees|rupaye|rupay)\W{1,3})?(loss|lost|profit|minus|plus|gay[aei]|nuk?saan|fayda|kama)", text[m.end():], re.I))


def more_hidden(text: str) -> str:
    """Mail addresses, a PAN with gaps, a code said before its name, phone numbers in threes, long account numbers. The length stays the same."""
    text = SPACED_PAN.sub(lambda m: re.sub(r"\w", "x", m[0]), MAIL.sub(lambda m: "x" * m[0].index("@") + m[0][m[0].index("@"):], text))
    return GROUPS.sub(lambda m: m[0] if amounts(m, text) else xs(m), OWN_CODE.sub(xs, text))


def personal(text: str) -> str:
    """Like hidden(), for words that also hold trade amounts: "500, 700, 1200 ka loss" has to stay readable."""
    text = more_hidden(text)
    text = PAN.sub(lambda m: "x" * len(m[0]), ACCOUNT.sub(lambda m: m[1] + "x" * len(m[2]), CODE.sub(lambda m: (m[1] or m[3]) + "x" * len(m[2] or m[4]), text)))
    return PHONE.sub(lambda m: m[0] if amounts(m, text) or re.fullmatch(r"\d{4} \d{4} \d{4}", m[0]) and RESULT.search(text) and not re.search(r"a+dha+r|आधार", text, re.I) else xs(m), NAMES.sub(lambda m: "x" * len(m[0]), UPI.sub(lambda m: "x" * m[0].index("@") + m[0][m[0].index("@"):], text)))


def parts(text: str) -> list[str]:
    """The message in sentences, for pointing at the one that shows a sign."""
    return [x.strip() for x in re.split(r"(?<=[.!?।])\s+|\n+", text) if re.search(CH, x)][:40]


def places(cover: str, signs: list[str]) -> dict[str, int]:
    """Which sentence shows each sign. Prism picks from the real sentences, so it cannot make up a quote."""
    lines = parts(cover)
    if len(lines) < 2 or not signs:
        return dict.fromkeys(signs, 0)
    got = judge(cover, {k: {"type": "choice", "instructions": f"Which part shows that the sender {SIGNS[k][0]}?", "criteria": {str(i): x for i, x in enumerate(lines)}} for k in signs})
    return {k: int(got[k]["choice"]) for k in signs}


def decide(seen: dict[str, str], a: dict) -> tuple[list[str], str]:
    """Signs and level from Prism's probabilities and from what our own rules saw."""
    p = lambda k: float(a[k]["noul"])
    if not all(math.isfinite(p(k)) for k in (*SIGNS, "scam")):
        raise SarvamError("Prism sent a score that is not a number.")
    kind = (a.get("kind") or {}).get("choice")
    calm = kind in ("warning", "service")
    # Asking for a PIN, or for money before a withdrawal, is too costly to miss: one calm answer from the model does not take our own rule away.
    signs = [k for k in SIGNS if p(k) >= SURE or k in seen and (p(k) >= BACKED or k in ("secret", "unlock") and not calm)]
    if float((a.get("threat") or {}).get("noul", 0)) >= SURE:
        return [*(k for k in signs if k != "hurry"), "hurry"], "stop"
    if kind == "talk" and signs == ["hurry"] and p("scam") < BACKED:              # "Finish the report today, it is urgent"
        signs = []
    if calm and p("scam") < CALM:                                                 # a bank's own notice: only what the model itself is sure of
        signs = [k for k in signs if p(k) >= SURE and k != "hurry" or k == "secret" and PIN_TO_GET.search(seen.get(k, ""))]
    return signs, level(signs) if signs else "slow" if p("scam") >= (CALM if calm else ALARM) else "none"


def level(signs) -> str:
    return "stop" if len(signs) > 1 or any(k in STRONG for k in signs) else "slow"


def known(text: str) -> bool:
    """Already judged, so answering again costs nothing."""
    return KEPT.get(hidden(text.strip()[:LONG])) is not None


def look(text: str, live: bool) -> dict:
    text = text.strip()[:LONG]
    seen, cover, used = rules(text), hidden(text), False
    signs, how, paid, words = list(seen), level(seen) if seen else "unsure", has_paid(text), dict(seen)
    if live:
        try:
            a = KEPT.get(cover)
            if a is None:
                a = judge(cover, ASKED)
                picked, _ = decide(seen, a)
                try:
                    a["at"] = places(cover, [k for k in picked if k not in seen])
                    KEPT.put(cover, a)
                except SarvamError as e:                     # the verdict stands; only the pointing at a sentence is missing
                    print("No places:", type(e).__name__)
                    a["at"] = {}
            signs, how = decide(seen, a)
            real, used = parts(text), True
            for k in signs:
                if k not in seen:
                    at = a["at"].get(k)
                    words[k] = real[at] if at is not None and at < len(real) and len(real) == len(parts(cover)) else ""
            paid = float(a["paid"]["noul"]) >= (.2 if paid else SURE) and (paid or not YOURS.search(text) and not TO_YOU.search(text))
        except (SarvamError, ValueError, KeyError, TypeError) as e:
            print("Check by rules only:", type(e).__name__)      # never the words
    if how in ("none", "unsure") and NEW_NUMBER.search(text) and (want := WANTS_MONEY.search(text)):
        signs, how, words["person"] = ["person"], "slow", want[0]
    if how != "stop" and "hurry" in signs and THREAT.search(text):
        how = "stop"
    ids = list(dict.fromkeys(m[0] for m in UPI.finditer(text)))[:3]
    return {"text": text, "cover": cover, "level": how, "signs": [{"sign": k, "words": clip(words[k]), "safe": clip(covered(words[k], text, cover))} for k in signs], "paid": paid, "ai": used,
            "upi": [{"id": u, "valid": u.split("@")[1].lower().startswith("valid")} for u in ids], "care": talk.is_distress(text)}
