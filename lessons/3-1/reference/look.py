"""老師端用的（validate_lesson、課程測試）：學員不用看，也不會複製到帳本。

在系統的暫存資料夾做一份「3-1 做完」的 my-ledger（reference/my-ledger 的檔，兩個存檔點），
再用學員拿到的同一支 start/look.py 去看它。
"""

import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
DONE = HERE / "my-ledger"
DATE = "2026-12-27T20:00:00+0800"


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
    ]
    subprocess.run(
        ["git", *who, *args], cwd=repo, env=env, check=True, capture_output=True
    )


def see(name: str) -> None:
    """做一份做完的 my-ledger，用 start/ 裡的那一支去看它。"""
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as tmp:
        repo = Path(tmp) / "my-ledger"
        shutil.copytree(DONE, repo)
        git(repo, "init", "-q", "-b", "main")
        git(repo, "add", ".gitignore", "ledger.py", "pyproject.toml", "uv.lock")
        git(repo, "commit", "-q", "-m", "帳本程式搬成自己的專案，帳不放進來")
        git(repo, "add", "tests")
        git(repo, "commit", "-q", "-m", "加上測試")
        env = dict(os.environ, MY_LEDGER=str(repo), PYTHONUTF8="1")
        script = HERE.parent / "start" / name
        subprocess.run([sys.executable, "-B", str(script)], env=env, check=True)


if __name__ == "__main__":
    see("look.py")
