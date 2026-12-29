"""做一份練習用的紀錄：熊的帳本，放在作業本隔壁的 bear-ledger（~/code/bear-ledger）。

在作業本資料夾打：uv run lessons/3-1/make_bear.py
它只新增 bear-ledger 這一個資料夾，不動你的作業本，也不連網。看完可以整個刪掉。
bear_history.txt 是課程準備的紀錄檔，git 照著它做出八個存檔點，所以每個人看到的代號都一樣。
"""

import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
BEAR = HERE.parents[2] / "bear-ledger"


def git(*args: str, feed: bytes | None = None) -> None:
    subprocess.run(["git", *args], cwd=BEAR, input=feed, check=True)


def main() -> None:
    sys.stdout.reconfigure(errors="replace")
    if BEAR.exists():
        print(f"已經有 {BEAR.name} 了，沒有動它：{BEAR}")
        print("想重做一份：先把那個資料夾改名或刪掉，再跑一次")
        return
    print(f"新增一個資料夾：{BEAR}")
    BEAR.mkdir()
    git("init", "-q", "-b", "main", "--object-format=sha1")
    git("config", "core.autocrlf", "false")  # Windows：換行不要換掉
    git("config", "core.quotepath", "false")  # 中文檔名照樣印出來
    # Windows 下載時可能把換行換成 \r\n，先換回來，代號才會一樣
    record = (HERE / "bear_history.txt").read_bytes().replace(b"\r\n", b"\n")
    git("fast-import", "--quiet", feed=record)
    git("reset", "-q", "--hard", "main")
    print("做好了，裡面有八個存檔點")


if __name__ == "__main__":
    main()
