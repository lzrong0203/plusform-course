# 2-7 第③圈：課程準備的金鑰掃描（不用改）。在帳本資料夾打：uv run lessons/2-7/key_scan.py
# 照 .env 裡 RATE_KEY 的值（還有練習站發的金鑰的樣子），檢查三件事：
#   1. 程式碼（.py）裡沒有金鑰   2. .env 沒進版本控制   3. log（.log）裡沒有金鑰
# 只讀、不改任何檔案，也不會把金鑰印出來（只印在哪個檔、第幾行）。
# 練習站自己（rate_server.py）不算：服務那一邊本來就知道自己發出去的金鑰。
import os
import shutil
import subprocess
from pathlib import Path

LEDGER = Path(__file__).resolve().parents[2]
PREFIX = "pypy-fake" + "-key-"   # 練習站發的金鑰都長這樣（拆成兩段寫，這支自己才不會被掃到）
SKIP_DIRS = {".git", ".venv", ".check", "__pycache__", ".pytest_cache", "node_modules"}
SKIP_FILES = {"rate_server.py", Path(__file__).name}   # 練習站自己、這支掃描


def env_key():
    """帳本最上層 .env 裡 RATE_KEY 的值；沒有 .env 或沒寫 RATE_KEY 就交回 None。"""
    path = LEDGER / ".env"
    if not path.is_file():
        return None
    for line in path.read_text(encoding="utf-8", errors="replace").splitlines():
        line = line.strip()
        if line.startswith("export "):
            line = line[len("export "):]
        name, sep, value = line.partition("=")
        if sep and name.strip() == "RATE_KEY":
            value = value.strip()
            if len(value) >= 2 and value[0] == value[-1] and value[0] in "'\"":
                value = value[1:-1]
            return value or None
    return None


def files(suffix):
    """帳本裡所有 suffix 結尾的檔（.git、.venv 這些資料夾不看）。"""
    out = []
    for root, dirs, names in os.walk(LEDGER):
        dirs[:] = sorted(d for d in dirs if d not in SKIP_DIRS)
        for name in sorted(names):
            if name.endswith(suffix):
                out.append(Path(root) / name)
    return out


def hits(paths, needles):
    """每個檔裡第一個出現金鑰的那一行：[(帳本裡的路徑, 第幾行)]。"""
    out = []
    for p in paths:
        try:
            lines = p.read_text(encoding="utf-8", errors="replace").splitlines()
        except OSError:
            continue
        for n, line in enumerate(lines, start=1):
            if any(x in line for x in needles):
                out.append((p.relative_to(LEDGER).as_posix(), n))
                break
    return out


def git(*args):
    env = dict(os.environ, GIT_OPTIONAL_LOCKS="0", GIT_TERMINAL_PROMPT="0", LC_ALL="C")
    return subprocess.run(["git", *args], cwd=LEDGER, env=env, capture_output=True, text=True, encoding="utf-8", errors="replace")


def main():
    if not (LEDGER / "pyproject.toml").is_file():
        print("這支要放在帳本的 lessons/2-7 裡，在帳本資料夾打：uv run lessons/2-7/key_scan.py")
        return
    key = env_key()
    needles = [PREFIX] + ([key] if key and len(key) >= 8 else [])
    print("金鑰掃描：照 .env 的 RATE_KEY 找（只讀，不改檔案、不印金鑰）")

    py = [p for p in files(".py") if p.name not in SKIP_FILES]
    found = hits(py, needles)
    if found:
        where = "、".join(f"{f} 第 {n} 行" for f, n in found[:3])
        print(f"✗ 程式碼裡有金鑰：{where}")
        print("  → 改成從 .env 讀（照 fx.py 的寫法），程式裡只寫 RATE_KEY 這個名字")
    else:
        print(f"✓ 程式碼裡沒有金鑰（看了 {len(py)} 個 .py）")

    if not (LEDGER / ".env").is_file() or key is None:
        print("✗ .env 沒進版本控制：帳本最上層還沒有 .env（或裡面沒有 RATE_KEY）")
        print("  → 照第①圈：建 .env，寫一行 RATE_KEY=練習站的金鑰")
    elif shutil.which("git") is None:
        print("✗ .env 沒進版本控制：找不到 git 這個指令（0-7 裝過）")
    elif not (LEDGER / ".git").exists():
        print("✗ .env 沒進版本控制：帳本還不是 git 存放庫（照 0-7 初始化）")
    elif git("ls-files", "--", ".env").stdout.strip():
        print("✗ .env 沒進版本控制：.env 已經在存檔點裡了")
        print("  → 打 git rm --cached .env（只是不再追蹤，檔案還在），再按存檔點")
    elif git("check-ignore", "-q", ".env").returncode != 0:
        print("✗ .env 沒進版本控制：.gitignore 還沒擋住它")
        print("  → 在帳本最上層的 .gitignore 寫一行 .env")
    else:
        print("✓ .env 沒進版本控制（.gitignore 擋住了）")
        if git("log", "--all", "--format=%h", "--", ".env").stdout.strip():
            print("  ⚠ 以前的存檔點裡有過 .env：真的金鑰要到服務那邊作廢、換一把新的")

    logs = files(".log")
    found = hits(logs, needles)
    if found:
        where = "、".join(f"{f} 第 {n} 行" for f, n in found[:3])
        print(f"✗ log 裡有金鑰：{where}")
        print("  → 程式改成 log 不寫金鑰，再把寫過金鑰的 log 刪掉")
    else:
        print(f"✓ log 裡沒有金鑰（看了 {len(logs)} 個 .log）")


if __name__ == "__main__":
    main()
