"""Loads keys from the nearest .env file. Never prints a value.

Check what is filled in:  python -m apna_circuit.settings
"""
import os
from pathlib import Path

GROUPS = {
    "Sarvam (needed now)": ["SARVAM_API_KEY"],
    "Upstox (real lock)": ["UPSTOX_API_KEY", "UPSTOX_API_SECRET", "UPSTOX_REDIRECT_URI"],
    "Backup phone call (optional)": ["SARVAM_AGENT_API_KEY", "SARVAM_ORG_ID", "SARVAM_WORKSPACE_ID", "SARVAM_APP_ID",
                                     "SARVAM_APP_VERSION", "SARVAM_CONNECTION_ID", "SARVAM_AGENT_PHONE", "MY_PHONE"],
}


def find(start=None):
    here = Path(start or Path(__file__).parent).resolve()
    return next((d / ".env" for d in (here, *here.parents) if (d / ".env").is_file()), None)


def load(path=None):
    """Fill os.environ from the file. A value already set in the terminal wins."""
    path = path or find()
    if not path:
        return None
    for line in Path(path).read_text(encoding="utf-8-sig").splitlines():
        name, eq, value = line.strip().partition("=")
        name, value = name.strip(), value.strip()
        if not eq or name.startswith("#"):
            continue
        if len(value) > 1 and value[0] == value[-1] and value[0] in "\"'":
            value = value[1:-1]
        if value:
            os.environ.setdefault(name, value)
    return path


if __name__ == "__main__":
    print("Reading:", load() or "no .env file found")
    for group, names in GROUPS.items():
        print("\n" + group)
        for n in names:
            print("  ", "filled " if os.environ.get(n) else "MISSING", n)
