"""Vercel entry point. Everything lives in apna_circuit/web.py."""
import sys
from http.server import BaseHTTPRequestHandler
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from apna_circuit import web  # noqa: E402


class handler(web.handler, BaseHTTPRequestHandler):  # Vercel looks for this class in this file
    pass
