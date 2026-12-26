"""Vercel entry point. Everything lives in apna_circuit/web.py."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from apna_circuit.web import handler  # noqa: E402,F401
