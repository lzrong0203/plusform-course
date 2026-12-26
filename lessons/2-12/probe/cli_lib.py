# check 用的小程式（學員不用看）：用 subprocess 真的打一次指令跑學員的 ledger.py，也用帳本 .venv 裡的 ruff、mypy、pytest 檢查（跟一行驗收指令同一套工具）。
# 每一次都把 ledger.py 複製到一個新的資料夾、放一份固定的 entries.csv，不動學員的帳。
import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROWS = ("日期,分類,金額\n2026-10-05,餐飲,120\n2026-10-18,交通,500\n2026-10-26,餐飲,85\n2026-11-01,餐飲,65\n"
        "2026-11-02,交通,500\n2026-11-09,娛樂,320\n2026-11-15,餐飲,240\n2026-11-28,餐飲,150\n"
        "2026-12-03,交通,500\n2026-12-12,餐飲,180\n")
# 把檢查關掉的寫法：ruff 的 noqa、mypy／pyright 的 ignore（大小寫、空白都算）
OFF = re.compile(r"#\s*(noqa|ruff\s*:\s*(noqa|file-ignore|ignore|disable)|type\s*:\s*ignore|mypy\s*:\s*ignore|pyright\s*:\s*ignore)", re.IGNORECASE)


def run(*args, stdin=""):
    """回傳（結束代碼, 印出來的, 錯誤訊息, 跑完的 entries.csv）；跑超過 10 秒回傳 None。"""
    d = Path(tempfile.mkdtemp(dir=HERE))
    shutil.copyfile(HERE / "ledger.py", d / "ledger.py")
    (d / "entries.csv").write_text(ROWS, encoding="utf-8")
    env = dict(os.environ, PYTHONIOENCODING="utf-8")
    try:
        p = subprocess.run([sys.executable, "-B", str(d / "ledger.py"), *args], input=stdin, capture_output=True, text=True,
                           encoding="utf-8", errors="replace", env=env, timeout=10)
    except subprocess.TimeoutExpired:
        return None
    return p.returncode, p.stdout, p.stderr, (d / "entries.csv").read_text(encoding="utf-8")


def cmd(*args):
    return "uv run lessons/2-12/v2/ledger.py " + " ".join(args) if args else "uv run lessons/2-12/v2/ledger.py"


def shown(text, n=6):
    lines = [ln for ln in text.strip().splitlines() if ln.strip()]
    if not lines:
        return "（什麼都沒印）"
    return "\n".join("      " + ln for ln in lines[-n:])


def tool(mod, *args, cwd=HERE):
    """用帳本 .venv 的 Python 跑 python -m <mod>。回傳（結束代碼, 印出來的）；帳本還沒裝這個工具回傳 None。"""
    env = dict(os.environ, PYTHONIOENCODING="utf-8", NO_COLOR="1", MYPY_FORCE_COLOR="0")
    env.pop("FORCE_COLOR", None)
    p = subprocess.run([sys.executable, "-m", mod, *args], cwd=cwd, capture_output=True, text=True,
                       encoding="utf-8", errors="replace", env=env, timeout=100)
    out = p.stdout + p.stderr
    if p.returncode != 0 and f"No module named {mod}" in out:
        return None
    return p.returncode, out


def lint(name, cwd=HERE, strict=True):
    """一行驗收指令的前三道（ruff check、ruff format --check、mypy --strict），只看 name 這個檔。回傳通過幾道、印出結果。"""
    steps = [("ruff check", "ruff", ("check", "--isolated", "--no-cache", "--output-format", "concise", name)),
             ("ruff format --check", "ruff", ("format", "--isolated", "--no-cache", "--check", name)),
             ("mypy --strict", "mypy", ("--strict", "--no-incremental", "--cache-dir", os.devnull, name))]
    if not strict:
        steps = steps[:2]
    ok = 0
    for label, mod, args in steps:
        got = tool(mod, *args, cwd=cwd)
        if got is None:
            print(f"{label} {name} → 帳本的 .venv 裡還沒有 {mod}：在帳本資料夾打 uv add --dev ruff mypy")
            continue
        code, out = got
        if code == 0:
            print(f"{label} {name} → 過")
            ok += 1
        else:
            keep = [ln for ln in out.splitlines() if ln.strip() and not ln.startswith("Found ") and "fixable with" not in ln]
            print(f"{label} {name} → 沒過：\n" + "\n".join("      " + ln for ln in keep[:8]))
    return ok, len(steps)
