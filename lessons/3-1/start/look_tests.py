"""把 my-ledger 最新的存檔點拿出來，在暫存資料夾跑一次它的測試。

看的是「存進去的」那一份，不是資料夾裡現在的樣子：忘了 git add 的，這裡就會少。
在作業本資料夾打：uv run lessons/3-1/look_tests.py（一樣只讀 my-ledger，不改、不連網）
"""

import os
import subprocess
import sys
import tempfile
from pathlib import Path

from look import git, ready, run, saved_files, say


def main() -> None:
    repo = ready()
    if repo is None:
        return
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as tmp:
        for name in saved_files(repo):
            if name.endswith(".py"):
                path = Path(tmp) / name
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_text(
                    git(repo, "show", f"HEAD:{name}").stdout, encoding="utf-8"
                )
        cmd = [
            sys.executable,
            "-B",
            "-m",
            "pytest",
            "-q",
            "-p",
            "no:cacheprovider",
            "tests",
        ]
        env = dict(os.environ, PYTHONUTF8="1")
        r = subprocess.run(
            cmd,
            cwd=tmp,
            env=env,
            check=False,
            stdin=subprocess.DEVNULL,
            capture_output=True,
            encoding="utf-8",
            errors="replace",
            timeout=90,
        )
    lines = (r.stdout + r.stderr).strip().splitlines()
    last = lines[-1].strip("= ") if lines else "什麼都沒印"
    names = [line.split("::")[-1] for line in lines if line.startswith("FAILED")]
    detail = f"存檔點裡的測試，{last}" + (f"（{'、'.join(names)}）" if names else "")
    todo = "在 my-ledger 打 uv run pytest 看哪裡紅；改好以後 git add、git commit"
    say("測試", r.returncode == 0, detail, todo)


if __name__ == "__main__":
    run(main)
