"""Sarvam Voice Agents: a live talk after the day has closed. Our key stays here; the browser gets one address that works once.

It is off until VOICE_AGENT holds "org/workspace/app" or "org/workspace/app/version". It cannot open the lock: nothing in this
app listens to it.
"""
from __future__ import annotations

import os
import re
from urllib.parse import urlparse

import requests

from .sarvam import SarvamError

BASE = "https://apps.sarvam.ai/api/app-runtime"


def setup() -> dict | None:
    m = re.fullmatch(r"([\w.-]{1,80})/([\w.-]{1,80})/([\w.-]{1,120})(?:/(\d{1,5}))?", os.environ.get("VOICE_AGENT", "").strip())
    return {"org": m[1], "workspace": m[2], "app": m[3], "version": int(m[4]) if m[4] else None} if m else None


def address() -> dict:
    a, key = setup(), os.environ.get("VOICE_AGENT_KEY") or os.environ.get("SARVAM_API_KEY")
    if not a or not key:
        raise ValueError("Seedhi baatcheet abhi band hai.")
    try:
        r = requests.get(f"{BASE}/orgs/{a['org']}/workspaces/{a['workspace']}/apps/{a['app']}/url", headers={"X-API-Key": key}, timeout=(4, 12), allow_redirects=False,
                         params={"interaction_type": "call", **({"version": a["version"]} if a["version"] else {})})
        d = r.json() if r.ok else {}
    except (requests.RequestException, ValueError) as e:
        raise SarvamError(f"Voice Agents: {type(e).__name__}") from e
    url = str(d.get("url") or "")
    if not r.ok or "\\" in url or urlparse(url).scheme != "wss" or not (urlparse(url).hostname or "").endswith(".sarvam.ai"):
        raise SarvamError(f"Voice Agents returned {r.status_code}")
    return {"url": url, "reference_id": str(d.get("reference_id") or ""), **{k: a[k] for k in ("org", "workspace", "app", "version")}}
