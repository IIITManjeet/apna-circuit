"""Sign-in with Supabase, if it is set up. Everything else works without it.

The address and the publishable key below are public by design: every browser that signs in sees them. The secret key is never used:
the database's own rules decide what each person can read, and how many checks they have left today.
"""
from __future__ import annotations

import os
import re

import requests


URL, KEY = "https://fhyhmldtguyvqvbnzfab.supabase.co", "sb_publishable_JCnjb7VoZyE7sf_Qq7dXPQ_CADn0Pj4"


def setup() -> dict | None:
    """Another project can be used through SUPABASE_URL and SUPABASE_KEY. SUPABASE_URL=off turns sign-in off."""
    url, key = os.environ.get("SUPABASE_URL", URL).strip().rstrip("/"), os.environ.get("SUPABASE_KEY", KEY).strip()
    if not re.fullmatch(r"https://[a-z0-9-]+\.supabase\.co", url) or not key or key.startswith("sb_secret_") or _is_service(key):
        return None
    return {"url": url, "key": key}


def _is_service(key: str) -> bool:
    """An old-style secret key put here by mistake must not reach browsers."""
    import base64
    try:
        body = key.split(".")[1]
        return b"service_role" in base64.urlsafe_b64decode(body + "=" * (-len(body) % 4))
    except (IndexError, ValueError):
        return False


def take_turn(token: str) -> int | None:
    """Turns left today after this one, -1 if none were left, None if the person is not signed in or Supabase is asleep."""
    s = setup()
    if not s or not re.fullmatch(r"[\w-]+\.[\w-]+\.[\w-]+", token or ""):
        return None
    try:
        r = requests.post(s["url"] + "/rest/v1/rpc/take_turn", json={}, timeout=5, headers={"apikey": s["key"], "Authorization": "Bearer " + token})
        n = r.json() if r.ok else None
        return n if isinstance(n, int) and not isinstance(n, bool) else None
    except (requests.RequestException, ValueError):
        print("Supabase did not answer")
        return None
