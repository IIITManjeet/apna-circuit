"""Latest headlines from SEBI and RBI, straight from their own feeds. Headlines and links only: no summary, no opinion."""
from __future__ import annotations

import re
import threading
import time
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime
from email.utils import parsedate_to_datetime
from xml.etree import ElementTree

import requests

FEEDS = {"SEBI": "https://www.sebi.gov.in/sebirss.xml", "RBI": "https://rbi.org.in/pressreleases_rss.xml"}
# SEBI's feed also carries orders that name private people. Those are left out.
SEBI_KEEP = re.compile(r"^https?://(www\.)?sebi\.gov\.in/(media-and-notifications/press-releases|legal/(circulars|master-circulars|regulations)|media-and-notifications/news-clarifications)/")
RBI_KEEP = re.compile(r"^https?://(www\.)?rbi\.org\.in/")
ROUTINE = re.compile(r"auction|treasury bill|money market operations|weekly statistical|reserve money|penalty on|directions under section|state government securities|underwriting", re.I)
KEEP_FOR, LIMIT = 1800, 3_000_000
_guard, _kept = threading.Lock(), {"at": 0.0, "items": []}


def when(text: str) -> str:
    text = re.sub(r"\s+", " ", text or "").strip()
    for read in (lambda: datetime.strptime(text[:12].strip(), "%d %b, %Y"), lambda: parsedate_to_datetime(text)):
        try:
            return read().strftime("%Y-%m-%d")
        except (ValueError, TypeError):
            pass
    return ""


def parse(source: str, body: bytes) -> list[dict]:
    out = []
    for item in ElementTree.fromstring(body[:LIMIT]).iter("item"):
        title = re.sub(r"\s+", " ", re.sub(r"<[^>]+>", "", item.findtext("title") or "")).strip()
        link, day = (item.findtext("link") or "").strip(), when(item.findtext("pubDate") or "")
        keep = SEBI_KEEP if source == "SEBI" else RBI_KEEP
        if title and day and keep.match(link) and not ROUTINE.search(title):
            out.append({"from": source, "title": title[:220], "link": re.sub("^http:", "https:", link), "day": day})
    return out


def fetch(source: str) -> list[dict]:
    try:
        r = requests.get(FEEDS[source], timeout=9, headers={"User-Agent": "Mozilla/5.0 (compatible; ApnaCircuit/1.0)"})
        r.raise_for_status()
        return parse(source, r.content)[:8]
    except (requests.RequestException, ElementTree.ParseError) as e:
        print("News skipped:", source, type(e).__name__)
        return []


def latest() -> list[dict]:
    with _guard:
        if _kept["items"] and time.time() - _kept["at"] < KEEP_FOR:
            return _kept["items"]
        with ThreadPoolExecutor(2) as pool:
            items = sorted((x for part in pool.map(fetch, FEEDS) for x in part), key=lambda x: x["day"], reverse=True)
        if items:
            _kept.update(at=time.time(), items=items)
        return items or _kept["items"]
