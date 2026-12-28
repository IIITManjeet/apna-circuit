"""The tests must never use the key in your own .env, or call Sarvam."""
import os

os.environ["SARVAM_API_KEY"] = ""
os.environ.setdefault("LIVE", "on")
