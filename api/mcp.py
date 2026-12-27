"""Vercel entry point for the Cowork connector. Everything lives in apna_circuit/connector.py."""
import sys
from http.server import BaseHTTPRequestHandler
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from apna_circuit import connector  # noqa: E402


class handler(connector.handler, BaseHTTPRequestHandler):  # Vercel looks for this class in this file
    pass
