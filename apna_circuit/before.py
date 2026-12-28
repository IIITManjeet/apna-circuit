"""Before a trade: the trader says why they want it, and Prism looks for five warning signs in their words.

A decision model answers yes-or-no questions with a probability. Code decides what to do with it: a sign over the line
is shown and a short pause is suggested. It never says whether the trade is good, and it never blocks one.
"""
from __future__ import annotations

import re

from . import check, talk
from .sarvam import SarvamError, judge
from .told import DANGER, RISK

# Each sign: the question for Prism, the words used when Sarvam is off, and which of the call's fixed sentences is spoken.
SIGNS = {
    "tip": ("Does the speaker want this trade because of a tip, a chat group, a video, a friend, or someone else's advice? Their own reading of the market is not that.",
            r"\btips?\b|telegram|whatsapp|youtube|insta|group|dost|bola hai|told me|टिप|दोस्त|ग्रुप", "other"),
    "revenge": ("Does the speaker want this trade in order to win back money they lost earlier? Only mentioning a loss is not that.",
                r"recover|wapas|vapas|badla|win (it|them|this|that) back|get (it|my money) back|वापस|रिकवर|बदला", "recover"),
    "big": ("Does the speaker plan to use a larger size than usual, double or triple the quantity, most of their money, or borrowed money?",
            r"double|triple|dugn|zyada lot|bada lot|poora paisa|saara paisa|all my money|loan|udhaar|borrow|डबल|दुगना|पूरा पैसा|उधार", "other"),
    "rush": ("Is the speaker in a hurry, or afraid of missing a move that is already happening?",
             r"jaldi|bhaag raha|miss (ho|kar)|nikal ja|fomo|right now|before it|hurry|जल्दी|भाग रहा|छूट", "other"),
    "sure": ("Does the speaker say this trade is certain or almost certain to win?",
             r"pakka|100 ?%|guarantee|sure shot|definitely|confirm|पक्का|गारंटी", "sure"),
}
EXIT = "Does the speaker say at what price, loss or time they will get out if this trade goes wrong? Hoping for a profit is not that."
EXITS = r"stop ?-?loss|\bsl\b|nikal ja(unga|ungi)|exit|cut (it|the loss)|स्टॉप|एग्जिट"
NO_EXIT = re.compile(rf"\b(no|not|never|without|won'?t|don'?t|nahi|nahin|nhi|bina)\b[^.!?।]{{0,25}}({EXITS})|({EXITS})[^.!?।]{{0,20}}(\b(nahi|nahin|nhi)\b|नहीं)|(बिना|नहीं)[^।]{{0,20}}({EXITS})", re.I)
LINE = {"revenge": 0.7, "big": 0.76}      # the others: 0.85. From 24 marked reasons. On 20 new ones, 0.85 for all found 18 exactly and raised no false sign; these two lines come from the 2 it missed. See tools/try_reasons.py


def take(text: str, online: bool) -> dict:
    text = text.strip()[:check.LONG]
    care, seen = talk.is_distress(text), {}
    if online and not care:                                          # plain words of despair do not wait for a model
        try:
            ask = {"danger": RISK, "exit": EXIT, **{k: q for k, (q, _, _) in SIGNS.items()}}
            seen = {k: float(v["noul"]) for k, v in judge(check.hidden(text), {k: {"type": "noul", "instructions": q} for k, q in ask.items()}).items()}
            care = care or seen["danger"] >= DANGER
        except (SarvamError, KeyError, TypeError, ValueError) as e:
            print("Prism skipped:", type(e).__name__)
            seen = {}
    used = bool(seen)
    if not seen:
        seen = {"exit": float(bool(re.search(EXITS, text, re.I))), **{k: float(bool(re.search(w, text, re.I))) for k, (_, w, _) in SIGNS.items()}}
    signs = sorted((k for k in SIGNS if seen[k] >= LINE.get(k, 0.85)), key=seen.get, reverse=True)
    return {"text": text, "ai": used, "care": care, "signs": [] if care else [{"sign": k, "sure": round(seen[k] * 100)} for k in signs], "exit": bool(seen["exit"] >= 0.5 or re.search(EXITS, text, re.I)) and not NO_EXIT.search(text)}


def reply(signs: list) -> list:
    """What is said aloud: only sentences the call already has, so it works in every language of the call."""
    line = next((SIGNS[s["sign"]][2] for s in signs if SIGNS[s["sign"]][2] != "other"), "other")
    return [(talk.LINES[line][1], ""), (talk.AGAIN[1], "")]
