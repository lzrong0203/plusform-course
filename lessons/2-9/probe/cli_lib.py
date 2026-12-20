# check 用的小程式（學員不用看）：用 subprocess 真的打一次指令，跑學員的 ledger.py。
# 每一次都把 ledger.py 複製到一個新的資料夾、放一份固定的 entries.csv，不動學員的帳。
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROWS = ("日期,分類,金額\n2026-10-05,餐飲,120\n2026-10-18,交通,500\n2026-10-26,餐飲,85\n2026-11-01,餐飲,65\n"
        "2026-11-02,交通,500\n2026-11-09,娛樂,320\n2026-11-15,餐飲,240\n2026-11-28,餐飲,150\n"
        "2026-12-03,交通,500\n2026-12-12,餐飲,180\n")


def run(*args):
    """回傳（結束代碼, 印出來的, 錯誤訊息, 跑完的 entries.csv）；跑超過 10 秒回傳 None。"""
    d = Path(tempfile.mkdtemp(dir=HERE))
    shutil.copyfile(HERE / "ledger.py", d / "ledger.py")
    (d / "entries.csv").write_text(ROWS, encoding="utf-8")
    env = dict(os.environ, PYTHONIOENCODING="utf-8")
    try:
        p = subprocess.run([sys.executable, "-B", str(d / "ledger.py"), *args], capture_output=True, text=True,
                           encoding="utf-8", errors="replace", env=env, timeout=10)
    except subprocess.TimeoutExpired:
        return None
    return p.returncode, p.stdout, p.stderr, (d / "entries.csv").read_text(encoding="utf-8")


def cmd(*args):
    return "uv run lessons/2-9/ledger.py " + " ".join(args) if args else "uv run lessons/2-9/ledger.py"


def shown(text):
    lines = [ln for ln in text.strip().splitlines() if ln.strip()]
    if not lines:
        return "（什麼都沒印）"
    return "\n".join("      " + ln for ln in lines[-6:])


def report_case(args, want, unwant=()):
    """跑一次 report，印出來的要有 want 的每一行、不能有 unwant 的；回傳 True／False，並印出結果。"""
    got = run(*args)
    if got is None:
        print(f"{cmd(*args)} → 跑了 10 秒還沒結束")
        return False
    code, out, err, _ = got
    if code != 0 or "Traceback" in err:
        print(f"{cmd(*args)} → 出錯了：\n{shown(err)}")
        return False
    lines = [ln.strip() for ln in out.splitlines()]
    miss = [w for w in want if w not in lines]
    extra = [w for w in unwant if w in lines]
    if miss or extra:
        why = f"應該印出「{miss[0]}」" if miss else f"不應該印出「{extra[0]}」"
        print(f"{cmd(*args)} → {why}，你的印出：\n{shown(out)}")
        return False
    print(f"{cmd(*args)} → 對")
    return True


def usage_error(args, must=()):
    """跑一次應該被擋下來的指令：結束代碼不是 0、印出 usage、沒有 Traceback，錯誤訊息裡有 must 的字。"""
    got = run(*args)
    if got is None:
        print(f"{cmd(*args)} → 跑了 10 秒還沒結束")
        return False
    code, out, err, data = got
    both = out + err
    if "Traceback" in err:
        print(f"{cmd(*args)} → 跳出一大段 Traceback，應該是一行看得懂的錯誤訊息：\n{shown(err)}")
        return False
    if code == 0 or "usage" not in both:
        print(f"{cmd(*args)} → 沒有被擋下來（應該印出 usage 和錯誤訊息），你的印出：\n{shown(both)}")
        return False
    if "unrecognized arguments" in both:
        print(f"{cmd(*args)} → 被擋下來了，可是原因是 ledger.py 還不認得這個參數（unrecognized arguments）：\n{shown(both)}")
        return False
    miss = [w for w in must if w not in both]
    if miss:
        print(f"{cmd(*args)} → 錯誤訊息裡沒有提到「{miss[0]}」：\n{shown(both)}")
        return False
    if data != ROWS:
        print(f"{cmd(*args)} → 被擋下來了，可是 entries.csv 還是多寫了一行")
        return False
    print(f"{cmd(*args)} → 對（被擋下來，印出看得懂的錯誤）")
    return True
