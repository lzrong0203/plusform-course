# 真的打一次指令，測 ledger.py 的每個子指令。
# 每個測試把 ledger.py 複製到暫存資料夾、放一份三筆的 entries.csv 再跑，不動你帳本裡的帳。
import os
import shutil
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent.parent
ROWS = "日期,分類,金額\n2026-10-05,餐飲,120\n2026-11-02,交通,500\n2026-11-15,餐飲,240\n"


def ledger(
    tmp_path: Path, *args: str, stdin: str = ""
) -> subprocess.CompletedProcess[str]:
    shutil.copyfile(HERE / "ledger.py", tmp_path / "ledger.py")
    data = tmp_path / "entries.csv"
    if not data.exists():
        data.write_text(ROWS, encoding="utf-8")
    env = dict(os.environ, PYTHONIOENCODING="utf-8")
    return subprocess.run(
        [sys.executable, str(tmp_path / "ledger.py"), *args],
        input=stdin,
        check=False,
        capture_output=True,
        text=True,
        encoding="utf-8",
        env=env,
        timeout=30,
    )


def test_add(tmp_path: Path) -> None:
    r = ledger(tmp_path, "add", "120", "餐飲")
    assert r.returncode == 0, r.stderr
    last = (tmp_path / "entries.csv").read_text(encoding="utf-8").splitlines()[-1]
    assert last.endswith(",餐飲,120")


def test_list(tmp_path: Path) -> None:
    r = ledger(tmp_path, "list")
    assert r.returncode == 0, r.stderr
    assert "2026-11-15 餐飲 240" in r.stdout


def test_report(tmp_path: Path) -> None:
    r = ledger(tmp_path, "report")
    assert r.returncode == 0, r.stderr
    assert "餐飲 360" in r.stdout
    assert "合計 860" in r.stdout


def test_no_command(tmp_path: Path) -> None:
    # 什麼子指令都沒打：要告訴使用的人該怎麼打（印出 usage、結束代碼不是 0），不是什麼都沒發生
    r = ledger(tmp_path)
    assert r.returncode != 0
    assert "usage" in r.stdout + r.stderr


def test_ask(tmp_path: Path) -> None:
    # ask：一題一題問，先問金額、再問分類
    r = ledger(tmp_path, "ask", stdin="120\n餐飲\n")
    assert r.returncode == 0, r.stderr
    last = (tmp_path / "entries.csv").read_text(encoding="utf-8").splitlines()[-1]
    assert last.endswith(",餐飲,120")


def test_first_add(tmp_path: Path) -> None:
    # 資料夾裡還沒有帳本檔：記的第一筆，report 要看得到（2-12 補的那幾行）
    shutil.copyfile(HERE / "ledger.py", tmp_path / "ledger.py")
    for args in (["add", "120", "餐飲"], ["report"]):
        r = subprocess.run(
            [sys.executable, str(tmp_path / "ledger.py"), *args],
            check=False,
            capture_output=True,
            text=True,
            encoding="utf-8",
            env=dict(os.environ, PYTHONIOENCODING="utf-8"),
            timeout=30,
        )
        assert r.returncode == 0, r.stderr
    assert "合計 120" in r.stdout
