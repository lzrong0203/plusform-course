# check 用的小程式（學員不用看）：第②圈 tests/test_cli.py 過 ruff（PLW1510 改好了）、排好版、沒有用 noqa 關掉，
# 而且拿正確版的 ledger.py 跑，五個測試都過（check=True 的話，沒給子指令那個會沒過）。
import shutil
import sys
from pathlib import Path

from cli_lib import HERE, OFF, lint, tool

src = (HERE / "test_cli.py").read_text(encoding="utf-8")
ok = 0
off = [ln.strip() for ln in src.splitlines() if OFF.search(ln)]
if off:
    print(f"test_cli.py 用註解把檢查關掉了：{off[0]}\n      拿掉它，照規則頁改 subprocess.run(...) 那一行")
else:
    ok += 1
names = ["test_add", "test_list", "test_report", "test_no_command", "test_ask"]
gone = [n for n in names if f"def {n}(" not in src]
if gone:
    print(f"test_cli.py 少了 {gone[0]}：課程準備的測試不要刪")
else:
    ok += 1
good, n = lint("test_cli.py", strict=False)
ok += good
shutil.copyfile(HERE / "ref_ledger.py", HERE.parent / "ledger.py")   # 正確版的 ledger.py 放到 tests/ 的上一層（lessons/2-10）
got = tool("pytest", "-q", "-p", "no:cacheprovider", "test_cli.py")
if got is None:
    print("pytest → 帳本的 .venv 裡還沒有 pytest：在帳本資料夾打 uv add --dev pytest")
else:
    code, out = got
    tail = [ln for ln in out.splitlines() if ln.strip()][-1:] or ["（什麼都沒印）"]
    if code == 0:
        print(f"pytest test_cli.py（用正確版的 ledger.py）→ 全過：{tail[0].strip('= ')}")
        ok += 1
    else:
        failed = [ln for ln in out.splitlines() if ln.startswith("FAILED")]
        print(f"pytest test_cli.py（用正確版的 ledger.py）→ 沒有全過：{tail[0].strip('= ')}"
              + ("".join("\n      " + ln for ln in failed[:3])))
print(f"test_cli.py：{ok}/{3 + n} 對")
sys.exit(0)
