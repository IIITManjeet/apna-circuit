"""Checks that the Sarvam key, model names and reply formats work. Prints no key.

Run it with SARVAM_API_KEY set:  python tools/check_sarvam.py
"""
import base64
import json
import os
import time

import requests

BASE, KEY = "https://api.sarvam.ai", os.environ.get("SARVAM_API_KEY", "")
SENTENCE = "आज मौसम अच्छा है और मुझे दो कप चाय चाहिए।"
result = {"key_found": bool(KEY)}


def call(name, path, **kw):
    start = time.time()
    try:
        r = requests.post(BASE + path, headers={"api-subscription-key": KEY}, timeout=60, **kw)
        body = r.json() if "json" in r.headers.get("content-type", "") else {}
        result[name] = {"status": r.status_code, "seconds": round(time.time() - start, 1), "fields": sorted(body)}
        if not r.ok:
            result[name]["error"] = json.dumps(body)[:300].replace(KEY, "***")
        return body if r.ok else {}
    except (requests.RequestException, ValueError) as e:
        result[name] = {"error": type(e).__name__}
        return {}


if KEY:
    spoken = call("speak", "/text-to-speech", json={"text": SENTENCE, "language_code": "hi-IN", "model": "bulbul:v4-flash"})
    sound = base64.b64decode((spoken.get("audios") or [""])[0])
    result.setdefault("speak", {})["audio_bytes"] = len(sound)
    result["speak"]["starts_with"] = sound[:4].decode("latin-1")
    if sound:
        heard = call("hear", "/speech-to-text", files={"file": ("check.wav", sound, "audio/wav")},
                     data={"model": "saaras:v4", "mode": "codemix", "language_code": "unknown"})
        result["hear"]["transcript"] = heard.get("transcript")
    schema = {"type": "object", "additionalProperties": False, "required": ["item", "count", "note"],
              "properties": {"item": {"type": "string", "enum": ["tea", "coffee"]}, "count": {"type": ["integer", "null"]},
                             "note": {"type": ["string", "null"]}}}
    out = call("understand", "/v1/chat/completions", json={
        "model": "sarvam-105b", "temperature": 0, "reasoning_effort": "low",
        "messages": [{"role": "system", "content": "Return JSON: item (tea or coffee), count, note (null if none)."},
                     {"role": "user", "content": SENTENCE}],
        "response_format": {"type": "json_schema", "json_schema": {"name": "order", "strict": True, "schema": schema}}})
    try:
        result["understand"]["answer"] = json.loads(out["choices"][0]["message"]["content"])
    except (KeyError, IndexError, TypeError, ValueError) as e:
        result["understand"]["parse_error"] = type(e).__name__
print(json.dumps(result, ensure_ascii=False, indent=2))
