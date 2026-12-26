"""Feedback: private unless the person says yes and the maker approves. The page and the database must agree."""
import re
from pathlib import Path

ROOT = Path(__file__).parents[1]
SQL = (ROOT / "db" / "schema.sql").read_text("utf-8")
JS = (ROOT / "apna_circuit" / "static" / "community.js").read_text("utf-8")
HTML = (ROOT / "apna_circuit" / "community.html").read_text("utf-8")


def test_the_page_reads_only_public_columns():
    allowed = set(re.search(r"grant select \(([^)]+)\) on public\.feedback", SQL).group(1).split(", "))
    assert set(re.search(r"select=([\w,]+)", JS).group(1).split(",")) <= allowed and not allowed & {"may_show", "shown", "clear", "trades"}
    assert "using (shown and may_show)" in SQL and not re.search(r"grant [^;]*(insert|update|delete)[^;]*public\.feedback", SQL)


def test_every_choice_is_one_the_database_accepts():
    for name in ("clear", "trades"):
        ok = set(re.findall(r"'(\w+)'", re.search(rf"{name} text not null check \({name} in \(([^)]*)\)", SQL).group(1)))
        assert set(re.findall(rf'name="{name}" value="(\w+)"', HTML)) == ok


def test_words_are_never_run_as_code():
    assert "innerHTML" not in JS and 'id="may"' in HTML and "checked" not in re.search(r"<input[^>]*id=\"may\"[^>]*>", HTML).group()
