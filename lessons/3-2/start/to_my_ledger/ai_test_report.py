# 測 report：只算哪個月。
import os
import shutil
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent.parent


def report(tmp_path: Path, rows: list[str], *args: str) -> list[str]:
    shutil.copyfile(HERE / "ledger.py", tmp_path / "ledger.py")
    text = "\n".join(["日期,分類,金額", *rows]) + "\n"
    (tmp_path / "entries.csv").write_text(text, encoding="utf-8")
    r = subprocess.run(
        [sys.executable, str(tmp_path / "ledger.py"), "report", *args],
        check=False,
        capture_output=True,
        text=True,
        encoding="utf-8",
        env=dict(os.environ, PYTHONIOENCODING="utf-8"),
        timeout=30,
    )
    assert r.returncode == 0, r.stderr
    return r.stdout.splitlines()


def test_month_same_year_only(tmp_path: Path) -> None:
    rows = ["2025-11-08,餐飲,890", "2026-11-01,餐飲,65"]
    assert report(tmp_path, rows, "--month", "2026-11") == [
        "餐飲 65 100%",
        "2026-11 合計 65",
    ]
