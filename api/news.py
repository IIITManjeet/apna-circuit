"""Vercel entry point for the headlines. Everything lives in apna_circuit/news.py."""
import json
import sys
from http.server import BaseHTTPRequestHandler
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from apna_circuit import news  # noqa: E402


class handler(BaseHTTPRequestHandler):  # Vercel looks for this class in this file
    def do_GET(self):
        items = news.latest()
        body = json.dumps({"items": items}, ensure_ascii=False).encode()
        self.send_response(200)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Cache-Control", "public, max-age=300, s-maxage=1800, stale-while-revalidate=86400" if items else "no-store")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)
