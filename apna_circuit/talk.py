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


def answer(meant: dict, state: str, why: str, at: str, turn: int) -> dict:
    """One reply. `turn` starts at 1. The call ends itself by the third answer."""
    end = END.get(state, END["locking"])
    if meant["kind"] == "distress":
        return {"text": CARE[0], "voice": CARE[1], "done": True, "kind": "distress"}
    if meant["kind"] == "stop":
        return {"text": "Aapne apni baat rakhi. " + end[0], "voice": "आपने अपनी बात रखी। " + end[1], "done": True, "kind": "stop"}
    if meant["kind"] == "unclear" and turn < 3:
        return {"text": "Theek se sunai nahi diya. Ek baar phir?", "voice": "ठीक से सुनाई नहीं दिया। एक बार फिर?", "done": False, "kind": "unclear"}
    text, voice = [], []
    if meant["words"]:
        text.append(f"Aapne abhi kaha, “{meant['words']}”."); voice.append(f"आपने अभी कहा, {meant['words']}।")
    line = LINES.get(meant["excuse"], LINES["other"]); text.append(line[0]); voice.append(line[1])
    if turn == 1:
        if why:
            text.append(f"Par subah aapne khud kaha tha, “{why}”."); voice.append(f"पर सुबह आपने खुद कहा था, {why}।")
        else:
            text.append(f"Par aapki apni limit {at} par aa gayi."); voice.append(f"पर आपकी अपनी limit {at} पर आ गई।")
        text.append(AGAIN[0]); voice.append(AGAIN[1])
        return {"text": " ".join(text), "voice": " ".join(voice), "done": False, "kind": "continue"}
    return {"text": " ".join([*text, end[0]]), "voice": " ".join([*voice, end[1]]), "done": True, "kind": "continue"}
