# 2-9 第③圈的需求（課程準備的，不用改）：report 加 --month。跟 test_cli.py 一樣，用 subprocess 真的打一次指令。
import os
import shutil
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent.parent   # lessons/2-9
ROWS = "日期,分類,金額\n2026-10-05,餐飲,120\n2026-11-02,交通,500\n2026-11-15,餐飲,240\n"


def ledger(tmp_path, *args):
    shutil.copyfile(HERE / "ledger.py", tmp_path / "ledger.py")
    (tmp_path / "entries.csv").write_text(ROWS, encoding="utf-8")
    env = dict(os.environ, PYTHONIOENCODING="utf-8")
    return subprocess.run([sys.executable, str(tmp_path / "ledger.py"), *args],
                          capture_output=True, text=True, encoding="utf-8", env=env, timeout=30)


def test_month_only(tmp_path):
    r = ledger(tmp_path, "report", "--month", "11")
    assert r.returncode == 0, r.stderr
    assert "餐飲 240" in r.stdout
    assert "合計 740" in r.stdout


def test_no_month_is_all(tmp_path):
    r = ledger(tmp_path, "report")
    assert r.returncode == 0, r.stderr
    assert "合計 860" in r.stdout


def test_bad_month(tmp_path):
    # 打錯月份：要看到看得懂的錯誤訊息（usage 加上哪裡錯），不是一大段 Traceback
    r = ledger(tmp_path, "report", "--month", "13")
    assert r.returncode != 0
    assert "--month" in r.stderr
    assert "unrecognized" not in r.stderr   # 不是因為還不認得 --month 才被擋
    assert "Traceback" not in r.stderr
