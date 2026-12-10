# check 用（學員不用看）：在暫存資料夾開一個空的 git 存放庫，放進學員帳本最上層的 .gitignore（只有這一個檔），
# 用真的 git（git check-ignore）問：哪些路徑會被擋住、哪些照樣存。不看這台電腦自己的全域設定，只看帳本的 .gitignore。
import shutil
import subprocess
from pathlib import Path

MUST = [".env", "fx.log", "lessons/2-7/rate_server.log", "logs/2026-12.log"]
KEEP = [".gitignore", "main.py", "pyproject.toml", "uv.lock", "lessons/2-7/fx.py", "lessons/2-7/daily.py",
        "lessons/2-7/tests/test_key.py", "lessons/2-6/rate.py", "data/ledger.csv"]
git = shutil.which("git")
if git is None:
    print("找不到 git 這個指令（0-7 裝過）")
    raise SystemExit(0)
empty = Path("plusform_empty_excludes").resolve()
empty.write_text("", encoding="utf-8")
base = [git, "-c", f"core.excludesFile={empty}"]
subprocess.run(base + ["init", "-q"], check=True, capture_output=True)


def ignored(path):
    return subprocess.run(base + ["check-ignore", "-q", "--no-index", path], capture_output=True).returncode == 0


for p in MUST:
    print(f"{p} → 不存" if ignored(p) else f"{p} → 會被存進去")
wrong = [p for p in KEEP if ignored(p)]
for p in wrong:
    print(f"{p} 也被擋掉了（不該擋）")
if not wrong:
    print("其他檔照樣存")
