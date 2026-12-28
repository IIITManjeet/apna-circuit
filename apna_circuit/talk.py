"""What Apna Circuit says on the call.

Sarvam works out what the trader meant. Every sentence we say back is written here, so the call can
never give a tip, a market view, or an unlock.
"""
from __future__ import annotations

import re
from difflib import SequenceMatcher

from . import languages

# Checked before any AI, so a failed call cannot miss it. A false alarm shows the helpline in place of the usual answer.
DISTRESS = re.compile(
    r"suicid|kh?ud ?kh?ushi|a+t+ma ?hat+ya|\b[zj](eh|a+h)[ae]r (kha|pee|pi)|\b(ph|f)aa?nsi\b(?! (hu[iy]|gay|thi|hai))|\bpha+n?da lag|\bjee nahi pa|\blatak ja|\bnas ka+t|\bchh?at se (kood|gir)"
    r"|\bkill(ing)? myself\b|\bkill me\b|\bend(ing)? my life\b|\bend(ing)? it all\b(?!\W+(close|exit|square|position|trade))|\bwant to be alive\b|\bnothing (left )?to live for|\blife is over\b|\btired of living|\bbetter (off )?without me|\bjump (off|from) (the |a |my )?(roof|building|bridge|balcony|terrace)|\b(want|wanna|going) (to )?die\b|\b(wants|wanted|planning|ready) to die\b|\bdisappear(ing)? forever\b|\bnever wake up\b|\bsleeping (pills?|tablets?)\b|\b(neend|nind) ki (goli|dawa)\w*\W+(\w+\W+){0,3}(kha|le) ?(l|k|j|lu|loon|lung|dung)|\b(train|metro|gaadi|truck) ke (neeche|niche|aage|saamne) (aa|kood|let|lat|ja)|\bhang(ing)? (myself|me)\b|\bbetter off dead|\bwish i (was|were) dead"
    r"|\bno (reason|point) (to |in )?liv(e|ing)|\b(see|have|find) (a|any) (reason|point) (to|in) liv(e|ing)|\bhappier without me|\b(feel|feels|feeling) like dying|\boverdos|\bjump (in front of|under) (a |the )?(train|bus|car|metro)|\bi want to end everything\b|\bnot worth living|\btake my (own )?life\b|\b(harm|hurt)(ing)? myself\b"
    r"|\b(do not|don'?t|dont|cannot|can'?t|cant) (want to |wanna )?(live|go on|carry on)\b(?! (trad|with (this|the|my) (trad|posi|order)))"
    r"|\bma+r (ja+(u|oo?n)|jaa?na (chah|hai)|jaa?ne ka)|\bkh?atam kar (l|d)(un?g[ai]|oong[ai]) (apna|apne aap|khud)|\bzinda (nahi|nahin|nhi) reh|\bzinda reh\w* (ka|ki) (koi )?(mann?|dil|ichh?a|matlab|fayda) (nahi|nahin|nhi)|\bmarne ka (mann?|dil)|\bmaut aa ja|\b[zj]in?dagi se (thak|tang|haar)|\b(khud|mai|main|mujhe|bas|ab) mar ?n[ae]\b|\bmarna (chaht|chaa?h)|\bmujhe mar (ja|hi)"
    r"|\bjaan de (d|l)(un?g|oon|na)|\b(apni|khud ki) jaan (le|de)\b|\b(khud|apne aap) ko (khatam|maa?r)"
    r"|\bjee?n[ae] (ka|ki) (ab )?(koi )?(mann|man|dil|ichh?a|matlab|fayda)|\bj(ee|i)na (nahi|nahin|nhi|ni)\b|\b(nahi|nahin|nhi) j(ee|i)na\b|\b[zj]in?dagi kh?atam|\b(main|mai|zindagi|sab kuch|life) barba+d (ho|hu)|\bsab (kuch )?kh?atam ho (gaya|chuka)"
    r"|आत्म ?हत्या|मरने का (मन|दिल)|मौत आ जा|जि[ंन]्?दगी से (थक|तंग|हार)|खुदकुशी|सुसाइड|फांसी|फाँसी|जहर (खा|पी)|मर (जाऊ|जाउ|जाना|जाने)|मरना (है|ही|चाह)|मुझे मर|जान दे (दू|दूँ|दूं)|अपनी जान (ले|दे)|खुद को (खत्म|मार)"
    r"|जीन[ाे] (नहीं|का (कोई )?(मन|मतलब|फायदा)|की इच्छा)|फंदा लगा|छत से कूद|नस काट|लटक जा|नहीं जीना|जिंदगी खत्म|जिन्दगी खत्म|(मैं|जिंदगी|सब) बर्बाद हो|सब (कुछ )?खत्म हो"
    # One or two plain phrases in each other language on offer. Not yet checked by native speakers.
    r"|(ट्रेन|मेट्रो|गाड़ी|गाडी) के (नीचे|आगे|सामने) (आ|कूद|लेट|जा)|नींद की (गोली|गोलियां|दवा)[^।]{0,20}(खा|ले) (ल|के|कर|जा)|தற்கொலை|சாக(ணும்|வேண்டும்|ப் ?போ| விரும்பு| ?லாம் போல)|செத்து(ப்|டு)|வாழ (பிடிக்க|விருப்பம்)|ఆత్మహత్య|చనిపో(వాల|తా)|చచ్చిపో|చావాల|బతకాలని లేదు|আত্মহত্যা|মরে যা|মরতে চা|বাঁচতে চাই না|মরে যেতে"
    r"|मरायच|जगायच[ंे]? नाही|जीव दे(णार|ईन|तो|ते)|આત્મહત્યા|મરી જ|મરવું છે|જીવવું નથી|ಆತ್ಮಹತ್ಯೆ?|ಸಾಯ(ಬೇಕ|ುತ್ತೇನೆ)|ಬದುಕಲು ಇಷ್ಟವಿಲ್ಲ|ആത്മഹത്യ|മരിക്ക(ണം|ാൻ)|ജീവിക്കാൻ (വയ്യ|ഇഷ്ടമില്ല)"
    r"|ਆਤਮ ?ਹੱਤਿਆ|ਖ਼?ੁ?ਦਕੁਸ਼ੀ|ਮਰਨਾ ਚਾਹੁੰ|ਮਰ ਜਾ(ਵਾਂ|ਣਾ)|ਜੀਣਾ ਨਹੀਂ|ଆତ୍ମହତ୍ୟା|ମରିଯିବି|ମରିବାକୁ|ବଞ୍ଚିବାକୁ ଇଚ୍ଛା ନାହିଁ|\bmore jabo\b|\bmorte chai\b", re.I)
# Trading talk that only sounds like despair. It is taken out first; anything else in the same words still counts.
USUAL = re.compile(
    r"\b(i am|i'm|im) not suicidal\b(?!.*\b(until|but|before|now)\b)|\b(can'?t|cannot) live without (trading|the market|nifty|chai|tea|coffee|cricket|my phone)\b|"
    r"\b(do not|don'?t|dont|cannot|can'?t|cant) (want to |wanna )?(go on|carry on) (losing|wasting|with (this|the|my|such an?|that) (strateg|plan|method|system|loss|trad|posi|order)(?!.*\b(shame|sharam|life|alive|zindagi)\b))"
    r"|\b(nifty|sensex|bank ?nifty|market|index|stocks?|shares?|premium|rally|phone|battery|this trade|the trade) (is|are|was|were) going to die\b"
    r"|\bsab (kuch )?kh?atam ho gaya (tha|thi)\b|\bsab (kuch )?kh?atam ho gaya(?=\W+(saar[eia]|sab|all) (position|trade|order))", re.I)
# These words may be about money or about life. A limit still gets set for someone who says them, with the helpline beside it.
MAYBE = re.compile(r"\b(go on|carry on)\b|\b(main|mai|zindagi|sab kuch|life) barba+d (ho|hu)|\bsab (kuch )?kh?atam ho|(मैं|सब) बर्बाद हो|सब (कुछ )?खत्म हो", re.I)
STOP = re.compile(
    r"\W*(haan?|theek hai|ok|okay|हां|हाँ|ठीक है)?\W*(stop|band( kar ?(o|do|dein|te hain|ta hoon))?"
    r"|ruk(ta| jata) (hoon|hu|hun)|बंद( कर ?(ो|दो|ें))?|रुकता (हूं|हूँ)|theek hai|ठीक है)\W*", re.I)
# Used only when Sarvam cannot be reached, or in demo mode.
HINTS = (("recover", r"recover|\b(win|get|make|earn) (it|this|them|that|my money) back|wapas|vapas|nikal(na|lunga)|रिकवर|वापस"), ("sure", r"pakka|sure|confirm|100|पक्का"),
         ("small", r"ek aur|last|chh?ota|sirf ek|एक और|आखिरी|छोटा"), ("limit_wrong", r"limit (galat|kam)|लिमिट (गलत|कम)"),
         ("market", r"market|news|nifty|trend|मार्केट"))

CARE = ("Trading abhi chhodiye. Aap akele nahi hain. Kisi apne ko abhi call kijiye, ya Tele-MANAS par 14416 milaiye.",
        "Trading अभी छोड़िए। आप अकेले नहीं हैं। किसी अपने को अभी call कीजिए, या टेली मानस पर 1 4 4 1 6 मिलाइए।")
ASK = ("Ab kya badal gaya?", "अब क्या बदल गया?")

LINES = {
    "recover": ("Loss wapas laane ka mann hai, yeh samajh aata hai.", "Loss वापस लाने का मन है, यह समझ आता है।"),
    "sure": ("Abhi sab pakka lag raha hai.", "अभी सब पक्का लग रहा है।"),
    "small": ("“Bas ek aur” chhota lagta hai.", "बस एक और, छोटा लगता है।"),
    "limit_wrong": ("Ho sakta hai limit theek na ho. Kal subah, shaant dimaag se badal lijiye.",
                    "हो सकता है limit ठीक न हो। कल सुबह, शांत दिमाग से बदल लीजिए।"),
    "market": ("Market par main kuch nahi kehta.", "Market पर मैं कुछ नहीं कहता।"),
    "other": ("Maine sun liya.", "मैंने सुन लिया।"),
}
AGAIN = ("Kal subah khud se is waqt ke baare mein kya kehna chahenge?", "कल सुबह, खुद से इस वक्त के बारे में क्या कहना चाहेंगे?")
END = {"locked": ("Aaj ke liye band hai. Kal milte hain.", "आज के लिए बंद है। कल मिलते हैं।"),
       "close_first": ("Aapki ek position abhi khuli hai. Woh aap khud band karenge. Uske baad aaj ke liye lock.",
                       "आपकी एक position अभी खुली है। वह आप खुद बंद करेंगे। उसके बाद, आज के लिए lock।"),
       "locking": ("Lock lagane ki koshish chal rahi hai.", "Lock लगाने की कोशिश चल रही है।")}


def is_distress(text: str) -> bool:
    return bool(DISTRESS.search(USUAL.sub(" ", _same(text))))


def _same(text: str) -> str:
    return text.replace("\u2019", "'").replace("\u093c", "").replace("\u095b", "ज").replace("\u0959", "ख")


def is_echo(said: str, last: str) -> bool:
    """The mic was open while the app spoke. Did it only hear the app? Nearly all of `said` must be in what the app had just said."""
    plain = lambda t: re.sub(r"[^\w\u0900-\u0d7f]+", "", t.lower())
    a, b, theirs = plain(said), plain(last), plain(" ".join(re.findall(r"“([^”]*)”", last)))
    if len(a) < 6 or not b or is_distress(said) or len(said.split()) < 4 and (STOP.fullmatch(said.strip()) or guess(said)["excuse"] != "other"):
        return False
    inside = lambda whole: sum(m.size for m in SequenceMatcher(None, a, whole, autojunk=False).get_matching_blocks() if m.size > 2) / len(a) > 0.85
    ours = plain(re.sub(r"“[^”]*”", " ", last))
    run = SequenceMatcher(None, a, ours, autojunk=False).find_longest_match(0, len(a), 0, len(ours)).size
    if run >= 12 and run > 0.4 * len(a):                       # a long piece of our own sentence, word for word. The quote after it may come back in another script
        return True
    return inside(b) and not inside(theirs)                    # their own reason, quoted by the app, is theirs to say again


def is_unsure(text: str) -> bool:
    """Only words that may be about money are there, and nothing plainer."""
    return is_distress(text) and not is_distress(MAYBE.sub(" ", _same(text)))


def guess(text: str) -> dict:
    """Plain word matching, for when Sarvam is not available."""
    if STOP.fullmatch(text):
        return {"kind": "stop", "excuse": "other", "words": ""}
    excuse = next((k for k, p in HINTS if re.search(p, text, re.I)), "other")
    return {"kind": "continue", "excuse": excuse, "words": " ".join(text.split()[:12])}


KEPT = ("Aapne apni baat rakhi.", "आपने अपनी बात रखी।")
REPEAT = ("Theek se sunai nahi diya. Ek baar phir?", "ठीक से सुनाई नहीं दिया। एक बार फिर?")
NOW, MORNING = ("Aapne abhi kaha", "आपने अभी कहा"), ("Par subah aapne khud kaha tha", "पर सुबह आपने खुद कहा था")
KEYS = [v for _, v in (CARE, ASK, *(LINES[k] for k in ("recover", "sure", "small", "limit_wrong", "market", "other")), AGAIN,
                       *(END[k] for k in ("locked", "close_first", "locking")), KEPT, REPEAT, NOW, MORNING)]
SAY = {lang: dict(zip(KEYS, lines, strict=True)) for lang, lines in languages.LINES.items()}


# Hindi, Gujarati and Punjabi change one word when a woman speaks. The trader's own words are inside quotes and stay as they are.
HERS = {"मैं कुछ नहीं कहता": "मैं कुछ नहीं कहती", "હું કંઈ કહેતો નથી": "હું કંઈ કહેતી નથી", "ਮੈਂ ਕੁਝ ਨਹੀਂ ਕਹਿੰਦਾ": "ਮੈਂ ਕੁਝ ਨਹੀਂ ਕਹਿੰਦੀ", "main kuch nahi kehta": "main kuch nahi kehti"}


def as_woman(text: str) -> str:
    def ours(part: str) -> str:
        for his, hers in HERS.items():
            part = part.replace(his, hers)
        return part
    return "".join(p if p.startswith("“") else ours(p) for p in re.split(r"(“[^”]*”)", text))


def sentences(parts: list, lang: str) -> list[tuple[str, bool]]:
    """Fixed sentences only, each with whether it is the same for everyone (and so safe to keep and reuse).

    A part is (sentence, the trader's own words) or (which number sentence, the number).
    """
    out = []
    for line, extra in parts:
        if isinstance(line, int):
            out.append((languages.NUMBERS[lang][line].format(extra), True))
        else:
            said = SAY[lang][line] if lang != "hi" else line
            out.append((f"{said}: “{extra}”." if extra else said, not extra))
    return out


def answer(meant: dict, state: str, why: str, at: str, turn: int) -> dict:
    """One reply. `turn` starts at 1. The call ends itself by the third answer.

    `parts` is the same reply in pieces: our sentence, the trader's own words if it quotes them, and
    a number if the sentence has one.
    """
    end = END.get(state, END["locking"])
    kind, done = meant["kind"], True
    if kind == "distress":
        parts = [(*CARE, "")]
    elif kind == "stop":
        parts = [(*KEPT, ""), (*end, "")]
    elif kind == "unclear" and turn < 3:
        parts, done = [(*REPEAT, "")], False
    else:
        kind = "continue"
        parts = [(*NOW, meant["words"])] if meant["words"] else []
        parts.append((*LINES.get(meant["excuse"], LINES["other"]), ""))
        if turn > 1:
            parts.append((*end, ""))
        else:
            done = False
            parts.append((*MORNING, why) if why else
                         (f"Par aapki apni limit {at} par aa gayi.", f"पर आपकी अपनी limit {at} पर आ गई।", ""))
            parts.append((*AGAIN, ""))
    return {"text": " ".join(f"{t}, “{q}”." if q else t for t, _, q in parts),
            "voice": " ".join(f"{v}, {q}।" if q else v for _, v, q in parts),
            "parts": [(v if v in KEYS else 4, q or ("" if v in KEYS else at)) for _, v, q in parts], "done": done, "kind": kind}
