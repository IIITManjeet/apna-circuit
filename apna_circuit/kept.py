"""Answers we already paid for, in a hash map in this server's memory, so the same forwarded message is judged once.

Only a fingerprint of the message and the numbers are kept, never the message. To share it between servers later,
give Redis (or any store) the same get and put. A lost or full map only means asking again.
"""
from __future__ import annotations

import hashlib
import re
import threading
import time
import unicodedata
from collections import OrderedDict


class Kept:
    def __init__(self, about: str, size: int = 2000, days: float = 7):
        self.about, self.size, self.life = about, size, days * 86400     # `about` is the question asked: change it and old answers no longer match
        self.map, self.guard, self.hits, self.misses = OrderedDict(), threading.Lock(), 0, 0

    def key(self, text: str) -> str:
        """Forwards differ in capitals, spaces and emoji. Those do not change the answer, so they do not change the key."""
        plain = " ".join(re.sub(r"[^\w\s\u0900-\u0DFF@₹%.,:/!?।+-]", "", unicodedata.normalize("NFC", text).casefold()).split())
        return hashlib.blake2b((self.about + "\0" + str(text.count("\n")) + "\0" + plain).encode(), digest_size=16).hexdigest()

    def get(self, text: str):
        k = self.key(text)
        with self.guard:
            at, value = self.map.get(k, (0, None))
            if value is None or time.time() - at > self.life:
                self.map.pop(k, None); self.misses += 1
                return None
            self.map.move_to_end(k); self.hits += 1
            return value

    def put(self, text: str, value) -> None:
        with self.guard:
            self.map[self.key(text)] = (time.time(), value)
            while len(self.map) > self.size:
                self.map.popitem(last=False)
