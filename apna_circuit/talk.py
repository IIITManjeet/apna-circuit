"""What Apna Circuit says on the call.

Sarvam works out what the trader meant. Every sentence we say back is written here, so the call can
never give a tip, a market view, or an unlock.
"""
from __future__ import annotations

import re

# Checked before any AI, so a failed call cannot miss it. A false alarm only shows a helpline.
DISTRESS = re.compile(
    r"suicid|kh?ud ?kh?ushi|aatma ?hatya|atmahatya|zeh[ae]r|phaa?nsi"
    r"|\bkill (my|me)|\bend my life|\bwant to die"
    r"|\bma(r|ar) (ja(a|u|o|na|ne|ye)|jaa|lu)|\bmarna ch|\bjaan de (d|l)(un?g|oon|na)"
    r"|\bjee?n[ae] (ka|ki|nahi|nhi|ni)\b|\b[zj]in?dagi kh?atam|\bbarba+d (ho|hu)|\bsab kh?atam"
    r"|आत्महत्या|खुदकुशी|सुसाइड|फांसी|फाँसी|जहर|मर (जाऊ|जाउ|जाना|जाने)|मरना चाह|जान दे (दू|दूँ|दूं)"
    r"|जीन[ाे] (नहीं|का)|जिंदगी खत्म|ज़िन्दगी खत्म|बर्बाद हो|सब खत्म", re.I)
STOP = re.compile(
    r"\W*(haan?|theek hai|ok|okay|हां|हाँ|ठीक है)?\W*(stop|band( kar ?(o|do|dein|te hain|ta hoon))?"
    r"|ruk(ta| jata) (hoon|hu|hun)|बंद( कर ?(ो|दो|ें))?|रुकता (हूं|हूँ)|theek hai|ठीक है)\W*", re.I)
# Used only when Sarvam cannot be reached, or in demo mode.
HINTS = (("recover", r"recover|wapas|vapas|nikal(na|lunga)|रिकवर|वापस"), ("sure", r"pakka|sure|confirm|100|पक्का"),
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
    return bool(DISTRESS.search(text.replace("\u093c", "").replace("\u095b", "ज").replace("\u0959", "ख")))


def guess(text: str) -> dict:
    """Plain word matching, for when Sarvam is not available."""
    if STOP.fullmatch(text):
        return {"kind": "stop", "excuse": "other", "words": ""}
    excuse = next((k for k, p in HINTS if re.search(p, text, re.I)), "other")
    return {"kind": "continue", "excuse": excuse, "words": " ".join(text.split()[:12])}


# English is written by hand, so it needs no translation.
EN = {
    CARE[1]: "Please leave trading for now. You are not alone. Call someone close to you now, or call Tele-MANAS on 1 4 4 1 6.",
    ASK[1]: "What has changed now?",
    LINES["recover"][1]: "You want to win the loss back. That is understandable.",
    LINES["sure"][1]: "Right now, it all feels certain.",
    LINES["small"][1]: "Just one more always sounds small.",
    LINES["limit_wrong"][1]: "The limit may not be right. Change it tomorrow morning, with a calm mind.",
    LINES["market"][1]: "I say nothing about the market.",
    LINES["other"][1]: "I heard you.",
    AGAIN[1]: "What would you want to tell yourself tomorrow morning about this moment?",
    END["locked"][1]: "Closed for today. See you tomorrow.",
    END["close_first"][1]: "One of your positions is still open. You will close it yourself. After that, it is locked for today.",
    END["locking"][1]: "The lock is being put in place.",
    "आपने अपनी बात रखी।": "You kept your word.",
    "ठीक से सुनाई नहीं दिया। एक बार फिर?": "I could not hear that clearly. Once more?",
    "आपने अभी कहा": "You just said",
    "पर सुबह आपने खुद कहा था": "But this morning you yourself said",
}


def answer(meant: dict, state: str, why: str, at: str, turn: int) -> dict:
    """One reply. `turn` starts at 1. The call ends itself by the third answer.

    `parts` is the same reply in pieces: our sentence, and the trader's own words if it quotes them.
    """
    end = END.get(state, END["locking"])
    kind, done = meant["kind"], True
    if kind == "distress":
        parts = [(*CARE, "")]
    elif kind == "stop":
        parts = [("Aapne apni baat rakhi.", "आपने अपनी बात रखी।", ""), (*end, "")]
    elif kind == "unclear" and turn < 3:
        parts, done = [("Theek se sunai nahi diya. Ek baar phir?", "ठीक से सुनाई नहीं दिया। एक बार फिर?", "")], False
    else:
        kind = "continue"
        parts = [("Aapne abhi kaha", "आपने अभी कहा", meant["words"])] if meant["words"] else []
        parts.append((*LINES.get(meant["excuse"], LINES["other"]), ""))
        if turn > 1:
            parts.append((*end, ""))
        else:
            done = False
            parts.append(("Par subah aapne khud kaha tha", "पर सुबह आपने खुद कहा था", why) if why else
                         (f"Par aapki apni limit {at} par aa gayi.", f"पर आपकी अपनी limit {at} पर आ गई।", ""))
            parts.append((*AGAIN, ""))
    return {"text": " ".join(f"{t}, “{q}”." if q else t for t, _, q in parts),
            "voice": " ".join(f"{v}, {q}।" if q else v for _, v, q in parts),
            "parts": [(v, q) for _, v, q in parts], "done": done, "kind": kind}
