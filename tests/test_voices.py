"""Every recorded lesson the page offers must really be in the repository, or the live site has no sound."""
import json
import subprocess
from pathlib import Path

HERE = Path(__file__).resolve().parent.parent


def test_every_recording_is_there_and_not_ignored_by_git():
    voices = json.loads((HERE / "apna_circuit/static/voices.js").read_text("utf-8").split("window.VOICES = ")[1].rstrip(";\n"))
    assert len(voices) == 26
    for folder in ("apna_circuit/static", "public/static"):
        files = [f"{folder}/say-{name}.mp3" for name in voices]
        assert all((HERE / f).stat().st_size > 50_000 for f in files)
        if (HERE / ".git").exists():
            hidden = subprocess.run(["git", "check-ignore", *files], cwd=HERE, capture_output=True, text=True).stdout
            assert not hidden, hidden
