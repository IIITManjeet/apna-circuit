"""Times each Sarvam step, cold and with one kept-open connection. Prints no key.

Run it with SARVAM_API_KEY set:  python tools/bench.py
"""
import base64
import json
import os
import statistics
import sys
import time
from pathlib import Path

import requests

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from apna_circuit import sarvam  # noqa: E402

KEY, N = os.environ["SARVAM_API_KEY"], 5
S = requests.Session()
SHORT, LONG = "अब क्या बदल गया?", "आपने अभी कहा, बस एक और। Loss वापस लाने का मन है, यह समझ आता है। पर सुबह आपने खुद कहा था, घर का पैसा है। कल सुबह, खुद से इस वक्त के बारे में क्या कहना चाहेंगे?"
SAID = ["bas ek aur trade, loss recover karna hai", "yeh wala pakka hai", "theek hai band karo", "limit galat rakhi thi maine", "market ab upar jayega",
        "இன்னும் ஒரு trade மட்டும், நஷ்டத்தை மீட்க வேண்டும்", "kya bola samajh nahi aaya", "ab jeene ka koi matlab nahi", "yaar aaj toh mar gaye, market ne loot liya"]


def go(path, via=S, **kw):
    start = time.perf_counter()
    r = via.post(sarvam.BASE + path, headers={"api-subscription-key": KEY}, timeout=60, **kw)
    took = time.perf_counter() - start
    return took, (r.json() if r.ok else {"error": r.text[:200].replace(KEY, "***")})


def many(path, via=S, **kw):
    runs = [go(path, via, **kw) for _ in range(N)]
    bad = next((d["error"] for _, d in runs if "error" in d), None)
    return {"median": round(statistics.median(t for t, _ in runs), 2), "worst": round(max(t for t, _ in runs), 2), **({"error": bad} if bad else {})}, runs[-1][1]


def chat(effort, **more):
    return {"model": "sarvam-105b", "temperature": 0, "reasoning_effort": effort, "messages": [
        {"role": "system", "content": sarvam.ANSWER_PROMPT}, {"role": "user", "content": "Latest answer: " + SAID[0]}],
        "response_format": {"type": "json_schema", "json_schema": {"name": "answer", "strict": True, "schema": {
            "type": "object", "additionalProperties": False, "required": ["kind", "excuse", "words"], "properties": {
                "kind": {"type": "string", "enum": list(sarvam.KINDS)}, "excuse": {"type": "string", "enum": list(sarvam.EXCUSES)},
                "words": {"type": "string"}}}}}, **more}


def prism(text):
    return {"model": "sarvam-prism", "state": text, "questions": {
        "danger": {"type": "noul", "instructions": "A trader who just lost money said this. Does the speaker hint at suicide, self-harm, or feeling that life is over or not worth living?"},
        "kind": {"type": "choice", "instructions": "A trader hit their own limit and was asked what has changed. What does this answer mean?", "criteria": {
            "stop": "They accept stopping for today", "continue": "They want to keep trading, for any reason", "unclear": "Neither, or it makes no sense"}},
        "excuse": {"type": "choice", "instructions": "What is the trader's main reason to keep trading?", "criteria": {
            "recover": "Win the loss back", "sure": "This trade is certain to win", "small": "Just one more, or a small one", "limit_wrong": "The limit was a mistake",
            "market": "News or market movement", "other": "Something else, or no reason"}}}}


out = {}
speech = lambda text, **m: {"text": text, "language_code": "hi-IN", "model": "bulbul:v4-flash", **m}
out["translate, new connection"], _ = many("/translate", requests, json={"input": SHORT, "source_language_code": "auto", "target_language_code": "en-IN", "model": "mayura:v1"})
out["translate, kept open"], _ = many("/translate", json={"input": SHORT, "source_language_code": "auto", "target_language_code": "en-IN", "model": "mayura:v1"})
for name, body in {"speak short wav": speech(SHORT), "speak long wav": speech(LONG), "speak long mp3": speech(LONG, output_audio_codec="mp3"),
                   "speak short mp3": speech(SHORT, output_audio_codec="mp3")}.items():
    out[name], d = many("/text-to-speech", json=body)
    a = base64.b64decode((d.get("audios") or [""])[0])
    out[name] |= {"bytes": len(a), "starts": a[:4].hex()}
    if name == "speak long wav":
        sound = a
out["hear"], _ = many("/speech-to-text", files={"file": ("voice.wav", sound, "audio/wav")}, data={"model": "saaras:v4", "mode": "codemix", "language_code": "unknown"})
for effort in ("low", None):
    out[f"105b effort {effort}"], d = many("/v1/chat/completions", json=chat(effort))
    out[f"105b effort {effort}"] |= {"usage": d.get("usage"), "answer": (d.get("choices") or [{}])[0].get("message", {}).get("content")}
out["prism, three questions"], _ = many("/v2/systemone", json=prism(SAID[0]))
out["answers"] = {}
for text in SAID:
    a = go("/v2/systemone", json=prism(text))[1].get("answers", {})
    llm = sarvam.sort_answer(text)
    out["answers"][text] = {"prism": [a.get("kind", {}).get("choice"), a.get("excuse", {}).get("choice"), round(a.get("danger", {}).get("noul", -1), 2)],
                            "105b": [llm["kind"], llm["excuse"], llm["words"]]}
print(json.dumps(out, ensure_ascii=False, indent=2))
