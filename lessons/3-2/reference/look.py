"""老師端用的（validate_lesson、課程測試）：學員不用看，也不會複製到帳本。

在系統的暫存資料夾做一份「3-2 做完」的 my-ledger：percent、fix-year、ai-merge 三條分支，main 上一次合併。
再用學員拿到的同一支 start/look.py 去看它。檔案一律從 reference/my-ledger 和 start/ 來，不手抄。
"""

import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
START = HERE.parent / "start"
DONE = HERE / "my-ledger"
DATE = "2026-12-28T20:00:00+0800"


def git(repo: Path, *args: str) -> None:
    env = dict(
        os.environ,
        GIT_CONFIG_NOSYSTEM="1",
        GIT_CONFIG_GLOBAL=os.devnull,
        GIT_AUTHOR_DATE=DATE,
        GIT_COMMITTER_DATE=DATE,
    )
    who = [
        "-c",
        "user.name=bear",
        "-c",
        "user.email=12345+bear@users.noreply.github.com",
        "-c",
        "core.autocrlf=false",
    ]
    subprocess.run(
        ["git", *who, *args], cwd=repo, env=env, check=True, capture_output=True
    )


def save(repo: Path, message: str) -> None:
    git(repo, "add", "-A")
    git(repo, "commit", "-q", "-m", message)


def build(repo: Path) -> None:
    """做出 3-2 做完的樣子。中間的存檔點只要分支接得對，內容用做完的檔代替。"""
    shutil.copytree(DONE, repo)
    (repo / "tests" / "test_report.py").unlink()
    (repo / "todo.txt").unlink()
    git(repo, "init", "-q", "-b", "main")
    save(repo, "帳本搬成自己的專案，帳不放進來")
    git(repo, "switch", "-q", "-c", "percent")
    git(repo, "commit", "-q", "--allow-empty", "-m", "report 每一類加上占比")
    git(repo, "switch", "-q", "main")
    git(repo, "switch", "-q", "-c", "fix-year")
    shutil.copyfile(
        START / "to_my_ledger" / "test_report.py", repo / "tests" / "test_report.py"
    )
    save(repo, "report 連年份一起比")
    git(repo, "switch", "-q", "main")
    git(repo, "merge", "-q", "fix-year")
    git(repo, "merge", "-q", "--no-ff", "--no-commit", "percent")
    shutil.copyfile(
        DONE / "tests" / "test_report.py", repo / "tests" / "test_report.py"
    )
    save(repo, "合併 percent：年份和占比都留下")
    git(repo, "switch", "-q", "-c", "ai-merge", "fix-year")
    git(repo, "merge", "-q", "--no-ff", "--no-commit", "percent")
    shutil.copyfile(START / "to_my_ledger" / "ai_ledger.py", repo / "ledger.py")
    save(repo, "AI 合的那一份")
    git(repo, "switch", "-q", "main")
    shutil.copyfile(DONE / "todo.txt", repo / "todo.txt")
    save(repo, "記一件待辦：合計是零的占比")


def main() -> None:
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as tmp:
        repo = Path(tmp) / "my-ledger"
        build(repo)
        env = dict(os.environ, MY_LEDGER=str(repo), PYTHONUTF8="1")
        look = START / "look.py"
        subprocess.run([sys.executable, "-B", str(look)], env=env, check=True)


if __name__ == "__main__":
    main()
