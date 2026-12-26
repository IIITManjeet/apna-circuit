import os

from apna_circuit.settings import load


def test_reads_env_file_without_overriding_terminal(tmp_path, monkeypatch):
    for n in ("T_A", "T_B", "T_C"):
        monkeypatch.delenv(n, raising=False)
    monkeypatch.setenv("T_D", "terminal")
    f = tmp_path / ".env"
    f.write_text('\ufeffT_A=one\n# T_C=no\nT_B = "a=b"\nT_C=\nT_D=file\n', encoding="utf-8")
    load(f)
    assert (os.environ["T_A"], os.environ["T_B"], os.environ["T_D"]) == ("one", "a=b", "terminal")
    assert "T_C" not in os.environ
    for n in ("T_A", "T_B"):
        monkeypatch.delenv(n)
