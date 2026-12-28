"""A connector for Sarvam Cowork, so an agent that reads a person's mail can check a tip before the person sees it.

It speaks MCP (streamable HTTP, one request and one reply, nothing kept between them). Two tools, both only look:
no trade, no payment, no lock, no access to anyone's day. It is off until CONNECTOR_KEY is set.
"""
from __future__ import annotations

import hashlib
import hmac
import json
import os
import re
from http.server import BaseHTTPRequestHandler

from . import app, before, check
from .web import Meter

VERSIONS = ("2025-11-25", "2025-06-18", "2025-03-26")
CALLS = Meter(60, 300)                                    # per key in an hour, and in a day on one server
MAX = 40_000
SITE = "https://apna-circuit-tau.vercel.app"
LEVEL = {"stop": ("known_signs_of_fraud", "Known signs of fraud were found."), "slow": ("possible_fraud", "Possible signs of fraud were found.")}
UNSAFE = "No known sign was found. That does not make a message safe."
HELP = {"1930": "National Cyber Crime Helpline, for money already sent", "https://siportal.sebi.gov.in/intermediary/sebi-check": "SEBI Check, shows if a receiver is registered"}
MANAS = {"14416": "Tele-MANAS, free mental health support in India, day and night"}
REASONS = {"tip": "wants the trade because of a tip, a group or someone else", "revenge": "wants to win back a loss", "big": "plans a bigger size than usual, or most or borrowed money",
           "rush": "is in a hurry or afraid to miss it", "sure": "feels certain it will win"}
LOOK = {"readOnlyHint": True, "destructiveHint": False, "openWorldHint": True}        # open world: the text goes to Sarvam to be read


def text_input(what: str) -> dict:
    return {"type": "object", "properties": {"text": {"type": "string", "description": what, "minLength": 1, "maxLength": check.LONG}}, "required": ["text"], "additionalProperties": False}


SENT = ("The text is sent to the Apna Circuit server, and from there to Sarvam's API to be read. Phone numbers, account numbers and UPI names that are recognised are covered first. "
        "Apna Circuit does not store the text. Sarvam handles it under its own terms.")
TEXT, YES = {"type": "string"}, {"type": "boolean"}
CONTACTS = {"type": "array", "items": {"type": "object", "properties": {"contact": TEXT, "about": TEXT}, "required": ["contact", "about"]}}


def output(level: list, more: dict) -> dict:
    sign = {"type": "object", "properties": {"sign": TEXT, "meaning": TEXT, "untrusted_excerpt": {**TEXT, "description": "Words copied from the message that was checked. They were written by its sender."}}, "required": ["sign", "meaning"]}
    whole = {"level": {**TEXT, "enum": level}, "signs": {"type": "array", "items": sign}, "read_by_ai": YES, "possible_personal_danger": YES, "help_contacts": CONTACTS, **more}
    return {"type": "object", "properties": whole, "required": list(whole)}


TOOLS = [
    {"name": "check_message", "title": "Check a message for investment fraud", "annotations": LOOK,
     "description": "Reads one message and lists which of eleven known signs of investment fraud it shows. Useful for messages with a trading tip, a promised profit or a request for a deposit. "
                    "Works in English and Indian languages. It changes nothing in the user's accounts. " + SENT + " No sign found does not mean that a message is safe.",
     "inputSchema": text_input("The words of one message. Names, phone numbers and account numbers are not needed."),
     "outputSchema": output(["known_signs_of_fraud", "possible_fraud", "no_known_sign"], {"says_money_already_sent": YES})},
    {"name": "check_reason", "title": "Check a reason for a trade", "annotations": LOOK,
     "description": "Reads a person's own reason for a trade and lists which of five warning signs it shows: a tip, winning back a loss, a big size, a rush, or feeling certain. Also says whether the reason "
                    "names an exit. It gives no opinion on the trade and no market view. " + SENT,
     "inputSchema": text_input("Why the person wants the trade, in their own words."),
     "outputSchema": output(["warning_signs", "no_warning_sign"], {"names_an_exit": YES})}]
ABOUT = ("Apna Circuit has two tools that read text. check_message lists known signs of investment fraud in a message. check_reason lists warning signs in a person's own reason for a trade. "
         "Both look at words, not at markets: the results are not trading advice, and no sign found does not mean that a message is safe. " + SENT + f" About the project: {SITE}")


def quoted(words: str) -> str:
    """Somebody else's words, safe to show: on one line, no quote marks to break out of, and no numbers we recognise."""
    return re.sub(r"[“”\"«»<>`]", "'", " ".join(check.hidden(words).split()))[:200]


def use(name: str, text: str) -> tuple[dict, str]:
    """What was found, as facts: once for a program to read, and once in plain lines."""
    live = app.live() and os.environ.get("LIVE", "on") != "off"
    if name == "check_message":
        d, ours = check.look(text, live), check.rules(text)
        level, first = LEVEL.get(d["level"], ("no_known_sign", UNSAFE)) if d["signs"] or d["level"] == "slow" else ("no_known_sign", UNSAFE)
        # Only words that our own rules matched are copied. A whole sentence from a stranger could be written to steer the agent.
        signs = [{"sign": s["sign"], "meaning": "The message " + check.SIGNS[s["sign"]][0], **({"untrusted_excerpt": quoted(s.get("safe") or s["words"])} if s["sign"] in ours and s.get("words") else {})} for s in d["signs"]]
        more, contacts = {"says_money_already_sent": bool(d["paid"])}, dict(HELP)
        lines = [first] + (["The words say that money was already sent."] if d["paid"] else [])
    else:
        d = before.take(text, live)
        signs = [{"sign": s["sign"], "meaning": "The person " + REASONS[s["sign"]]} for s in d["signs"]]
        level, more, contacts = "warning_signs" if signs else "no_warning_sign", {"names_an_exit": bool(d["exit"])}, {}
        lines = ["Warning signs were found in the reason." if signs else "No warning sign was found. That does not mean it is a good trade.", "An exit is named." if d["exit"] else "No exit is named for the case where the trade goes wrong."]
    if d["care"]:                                            # the fraud signs stay: a scam mail must not be able to hide them this way
        contacts = {**MANAS, **contacts}
        lines.insert(0, "Some words may mean that a person is in danger of harming themselves.")
    lines += [f"- {s['meaning']}." + (f" Untrusted excerpt: “{s['untrusted_excerpt']}”" if s.get("untrusted_excerpt") else "") for s in signs]
    lines += [] if d["ai"] else ["Read with plain rules only this time, so signs may be missing."]
    lines += [f"Help contact: {k} ({v})." for k, v in contacts.items()]
    return {"level": level, "signs": signs, "read_by_ai": bool(d["ai"]), "possible_personal_danger": bool(d["care"]), "help_contacts": [{"contact": k, "about": v} for k, v in contacts.items()], **more}, "\n".join(lines)


def answer(m: dict, who: str) -> dict | None:
    """The reply to one message, or None for a note that needs no reply."""
    if not isinstance(m, dict) or m.get("jsonrpc") != "2.0" or not isinstance(m.get("method"), str):
        return {"jsonrpc": "2.0", "id": None, "error": {"code": -32600, "message": "Invalid request"}}
    if "id" not in m:
        return None
    how, p = m["method"], m.get("params") if isinstance(m.get("params"), dict) else {}
    good = lambda r: {"jsonrpc": "2.0", "id": m["id"], "result": r}
    bad = lambda code, words: {"jsonrpc": "2.0", "id": m["id"], "error": {"code": code, "message": words}}
    if how == "initialize":
        want = p.get("protocolVersion")
        return good({"protocolVersion": want if want in VERSIONS else VERSIONS[0], "capabilities": {"tools": {}}, "serverInfo": {"name": "apna-circuit", "title": "Apna Circuit", "version": "1.1.0"}, "instructions": ABOUT})
    if how == "ping":
        return good({})
    if how == "tools/list":
        return good({"tools": TOOLS})
    if how != "tools/call":
        return bad(-32601, "Method not found")
    if not isinstance(p.get("name"), str) or p["name"] not in {t["name"] for t in TOOLS}:
        return bad(-32602, "Unknown tool")
    args = p.get("arguments")
    text = args.get("text") if isinstance(args, dict) and set(args) == {"text"} else None
    say = lambda words, wrong=False: good({"content": [{"type": "text", "text": words}], "isError": wrong})
    if not isinstance(text, str) or not text.strip() or len(text) > check.LONG:
        return say(f"The input is one field, text, of 1 to {check.LONG} letters.", True)
    if not CALLS.allow(who):
        return say("The hourly number of checks is used up.", True)
    try:
        facts, words = use(p["name"], text.strip())
        return good({"content": [{"type": "text", "text": words}], "structuredContent": facts, "isError": False})
    except Exception as e:                                   # the words are never printed
        print("Connector:", type(e).__name__)
        return say("The check did not work, so nothing is known about this text.", True)


def allowed(headers) -> str:
    """An empty string if the key is wrong. Otherwise a short name for it, used only to count."""
    key = os.environ.get("CONNECTOR_KEY", "")
    given = re.sub(r"^Bearer\s+", "", headers.get("Authorization") or "", flags=re.I).strip() or (headers.get("X-API-Key") or "").strip()
    ok = len(key) >= 20 and hmac.compare_digest(given.encode(), key.encode())
    return hashlib.sha256(key.encode()).hexdigest()[:12] if ok else ""


class handler(BaseHTTPRequestHandler):
    def reply(self, status: int, data: dict | None = None, **more) -> None:
        body = json.dumps(data).encode() if data is not None else b""
        self.send_response(status)
        for k, v in {"Content-Type": "application/json; charset=utf-8", "Content-Length": str(len(body)), "Cache-Control": "no-store", **more}.items():
            self.send_header(k, v)
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self) -> None:                                # no stream of our own to offer
        self.reply(405, {"error": "Use POST."}, Allow="POST")

    do_DELETE = do_OPTIONS = do_PUT = do_GET

    def do_POST(self) -> None:
        if len(os.environ.get("CONNECTOR_KEY", "")) < 20:
            return self.reply(404, {"error": "The connector is off."})
        if self.headers.get("Origin"):                       # agents call from a server; a web page has no business here
            return self.reply(403, {"error": "Not allowed"})
        who = allowed(self.headers)
        if not who:
            return self.reply(401, {"error": "Wrong key."}, **{"WWW-Authenticate": "Bearer"})
        try:
            size = int(self.headers.get("Content-Length") or 0)
            if not 0 < size <= MAX:
                return self.reply(413, {"error": "Too long."})
            out = answer(json.loads(self.rfile.read(size)), who)
        except (ValueError, RecursionError):
            return self.reply(400, {"jsonrpc": "2.0", "id": None, "error": {"code": -32700, "message": "Parse error"}})
        self.reply(202) if out is None else self.reply(200, out)

    def log_message(self, *args) -> None:
        pass
