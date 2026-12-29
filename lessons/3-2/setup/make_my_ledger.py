"""還沒有 my-ledger 的人用：照 3-1 做完的樣子，做一份 ~/code/my-ledger。

在課程資料夾打：uv run lessons/3-2/setup/make_my_ledger.py
已經有 my-ledger 就不動它，只告訴你怎麼改名留著。要放別的地方，先設環境變數 MY_LEDGER。
"""

import os
import shutil
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
LAST = HERE.parents[1] / "3-1" / "reference" / "my-ledger"  # 3-1 做完的檔
SAVE_1 = "帳本搬成自己的專案，帳不放進來"
SAVE_2 = "補一個測試：還沒有帳的時候，記第一筆也要算得到"
ROWS = """日期,分類,金額
2026-10-05,餐飲,120
2026-10-18,交通,500
2026-10-26,餐飲,85
2026-11-01,餐飲,65
2026-11-02,交通,500
2026-11-09,娛樂,320
2026-11-15,餐飲,240
2026-11-28,餐飲,150
2026-12-03,交通,500
2026-12-12,餐飲,180
2025-11-08,餐飲,390
2025-11-22,居家,800
"""


def git(repo: Path, *args: str) -> None:
    subprocess.run(["git", *args], cwd=repo, check=True)


def main() -> None:
    sys.stdout.reconfigure(errors="replace")
    place = os.environ.get("MY_LEDGER") or Path.home() / "code" / "my-ledger"
    repo = Path(place).expanduser()
    if repo.exists():
        print(f"{repo.as_posix()} 已經有了，沒有動它。")
        print("想重新來一次，先把它改名留著，再打一次這行指令：")
        print("  mv ~/code/my-ledger ~/code/my-ledger-old")
        return
    shutil.copytree(LAST, repo)
    (repo / "entries.csv").write_text(ROWS, encoding="utf-8")
    try:
        git(repo, "init", "-q", "-b", "main")
        test = repo / "tests" / "test_cli.py"
        full = test.read_text(encoding="utf-8")
        first = full[: full.index("\n\ndef test_first_add")]
        test.write_text(first, encoding="utf-8")
        git(repo, "add", ".gitignore", "ledger.py", "pyproject.toml", "uv.lock")
        git(repo, "add", "tests")
        git(repo, "commit", "-q", "-m", SAVE_1)
        test.write_text(full, encoding="utf-8")
        git(repo, "add", "tests/test_cli.py")
        git(repo, "commit", "-q", "-m", SAVE_2)
    except subprocess.CalledProcessError:
        shutil.rmtree(repo, ignore_errors=True)
        print("git 沒有存成功，所以先拿掉了。照 0-7 設好名字和信箱，再打一次。")
        return
    print(f"做好了：{repo.as_posix()}，兩個存檔點、12 筆練習的帳（帳不會進存檔點）")
    print("接下來打：cd ~/code/my-ledger")
    print("再打：uv sync")
    print("再打：uv run pytest（要看到 11 passed）")


if __name__ == "__main__":
    main()
