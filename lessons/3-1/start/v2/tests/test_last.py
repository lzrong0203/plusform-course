# 2-10：last 子指令的測試（課程準備的，不用改；第③圈交辦用）。
# 把 ledger.py 複製到暫存資料夾、放一份三筆的 entries.csv，打 last 餐飲，看印出來的是不是餐飲最後一筆。
import os
import shutil
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent.parent  # lessons/2-10
ROWS = "日期,分類,金額\n2026-10-05,餐飲,120\n2026-11-02,交通,500\n2026-11-15,餐飲,240\n"


def test_last(tmp_path: Path) -> None:
    shutil.copyfile(HERE / "ledger.py", tmp_path / "ledger.py")
    (tmp_path / "entries.csv").write_text(ROWS, encoding="utf-8")
    env = dict(os.environ, PYTHONIOENCODING="utf-8")
    r = subprocess.run(
        [sys.executable, str(tmp_path / "ledger.py"), "last", "餐飲"],
        check=False,
        capture_output=True,
        text=True,
        encoding="utf-8",
        env=env,
        timeout=30,
    )
    assert r.returncode == 0, r.stderr
    assert r.stdout.strip() == "2026-11-15 餐飲 240"
