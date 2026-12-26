# 2-12 第三部分：老師的標準測試（起點檔的範例，加上三個情況）。
# export_month 是課程寫好的（不用改）：把 ledger.py 複製到暫存資料夾、放你給的帳，真的打一次 export。不動你帳本裡的帳。
# 它交回 CSV 的每一列；那個月沒有存檔，就交回 None。
import csv
import os
import shutil
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent.parent  # lessons/2-12/v2


def export_month(tmp_path: Path, rows: list[str], month: str) -> list[list[str]] | None:
    shutil.copyfile(HERE / "ledger.py", tmp_path / "ledger.py")
    text = "\n".join(["日期,分類,金額", *rows]) + "\n"
    (tmp_path / "entries.csv").write_text(text, encoding="utf-8")
    cmd = [sys.executable, str(tmp_path / "ledger.py"), "export", month]
    env = dict(os.environ, PYTHONIOENCODING="utf-8")
    r = subprocess.run(
        cmd, capture_output=True, encoding="utf-8", check=False, env=env, timeout=30
    )
    assert r.returncode == 0, r.stderr
    out = tmp_path / f"report-{month}.csv"
    if not out.exists():
        return None
    with open(out, encoding="utf-8-sig", newline="") as f:
        return list(csv.reader(f))


def test_one_month(tmp_path: Path) -> None:
    rows = ["2026-11-02,交通,500", "2026-11-01,餐飲,65", "2026-11-15,餐飲,240"]
    assert export_month(tmp_path, rows, "2026-11") == [
        ["分類", "合計"],
        ["交通", "500"],
        ["餐飲", "305"],
        ["總計", "805"],
    ]


def test_other_year(tmp_path: Path) -> None:
    rows = ["2025-11-08,餐飲,90", "2026-11-01,餐飲,65"]
    assert export_month(tmp_path, rows, "2026-11") == [
        ["分類", "合計"],
        ["餐飲", "65"],
        ["總計", "65"],
    ]


def test_refund(tmp_path: Path) -> None:
    rows = ["2026-11-02,娛樂,320", "2026-11-05,娛樂,-100"]
    assert export_month(tmp_path, rows, "2026-11") == [
        ["分類", "合計"],
        ["娛樂", "220"],
        ["總計", "220"],
    ]


def test_no_entries(tmp_path: Path) -> None:
    assert export_month(tmp_path, ["2026-10-05,餐飲,120"], "2026-11") is None
