"""Copies the page into public/ for hosting:  python build_public.py"""
import shutil
from pathlib import Path

here, src = Path(__file__).parent, Path(__file__).parent / "apna_circuit"
out = here / "public"
shutil.copytree(src / "static", out / "static", dirs_exist_ok=True)
page = (src / "page.html").read_text(encoding="utf-8")
for old in (out / "static").glob("*"):
    if not (src / "static" / old.name).exists():
        old.unlink()
for name, to in (("home", "index"), ("learn", "learn"), ("notes", "notes"), ("check", "check"), ("profile", "profile"), ("community", "community"), ("broker", "broker"), ("limit", "limit")):
    shutil.copy(src / f"{name}.html", out / f"{to}.html")
(out / "app.html").write_text(page.replace('data-theme="classic">', 'data-theme="classic" data-web>', 1), encoding="utf-8")
shutil.copy(src / "static" / "favicon.ico", out / "favicon.ico")        # browsers, search and link previews ask for it by this name
