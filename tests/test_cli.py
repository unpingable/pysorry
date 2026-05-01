from __future__ import annotations

from pathlib import Path

import pytest

from sorry._cli import main


def _write(tmp_path: Path, name: str, content: str) -> Path:
    p = tmp_path / name
    p.write_text(content, encoding="utf-8")
    return p


def test_check_clean_exits_zero(tmp_path: Path, capsys):
    _write(tmp_path, "ok.py", "x = 1\n")
    rc = main(["check", str(tmp_path)])
    assert rc == 0
    out = capsys.readouterr().out
    assert "Clean" in out


def test_check_with_obligation_exits_one(tmp_path: Path, capsys):
    _write(
        tmp_path,
        "bad.py",
        "from sorry import sorry\n\ndef f():\n    sorry('nope')\n",
    )
    rc = main(["check", str(tmp_path)])
    assert rc == 1
    out = capsys.readouterr().out
    assert "Build failed" in out
    assert "nope" in out


def test_list_clean_exits_zero(tmp_path: Path, capsys):
    _write(tmp_path, "ok.py", "x = 1\n")
    rc = main(["list", str(tmp_path)])
    assert rc == 0
    out = capsys.readouterr().out
    assert "No obligations" in out


def test_list_with_obligation_exits_zero(tmp_path: Path, capsys):
    _write(
        tmp_path,
        "bad.py",
        "from sorry import sorry\n\ndef f():\n    sorry('nope', issue='AG-9')\n",
    )
    rc = main(["list", str(tmp_path)])
    assert rc == 0
    out = capsys.readouterr().out
    assert "Found 1 obligation" in out
    assert "AG-9" in out


def test_check_groups_expired_separately(tmp_path: Path, capsys):
    _write(
        tmp_path,
        "stale.py",
        "from sorry import sorry\n\ndef f():\n    sorry('old', expires='1999-01-01')\n",
    )
    rc = main(["check", str(tmp_path)])
    assert rc == 1
    out = capsys.readouterr().out
    assert "EXPIRED" in out


def test_missing_path_exits_two(tmp_path: Path, capsys):
    with pytest.raises(SystemExit) as ei:
        main(["check", str(tmp_path / "does_not_exist")])
    assert ei.value.code == 2
    err = capsys.readouterr().err
    assert "path not found" in err
