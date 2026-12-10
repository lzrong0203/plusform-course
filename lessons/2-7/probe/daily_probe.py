# check 用（學員不用看）：另一組沒看過的情況，呼叫學員的 get_key、daily_rate。
# 金鑰是 check 自己的假金鑰，練習站換成假回應（MockTransport），不讀 .env、不打真網路。
import io
import os
import tempfile
from contextlib import redirect_stdout
from pathlib import Path

import httpx

os.environ["PYTHON_DOTENV_DISABLED"] = "1"
os.environ.pop("RATE_KEY", None)
HIDDEN = "hidden-key-8899"
out = io.StringIO()
with redirect_stdout(out):
    from daily import daily_rate, get_key


def missing(label):
    try:
        with redirect_stdout(out):
            get_key()
    except Exception as exc:
        msg = str(exc)
        if "RATE_KEY" in msg and ".env" in msg:
            print(f"{label} → 報錯（有寫 RATE_KEY 和 .env）")
        else:
            print(f"{label} → 報錯，可是訊息沒寫 RATE_KEY 或 .env：{type(exc).__name__}")
        return
    print(f"{label} → 沒有報錯")


missing("沒設 RATE_KEY")
os.environ["RATE_KEY"] = ""
missing("RATE_KEY 是空的")


def handler(request):
    if request.headers.get("Authorization") != f"Bearer {HIDDEN}":
        return httpx.Response(401)
    return httpx.Response(200, json=[{"date": "2026-12-05", "base": "USD", "quote": "TWD", "rate": 29.9}])


os.environ["RATE_KEY"] = HIDDEN
log = Path(tempfile.mkdtemp(prefix="plusform-keylog-")) / "fx.log"
try:
    with redirect_stdout(out):
        rate = daily_rate(httpx.Client(transport=httpx.MockTransport(handler)), log)
    print("有金鑰 →", rate)
except Exception as exc:
    print("有金鑰 → 當掉：", type(exc).__name__)
text = log.read_text(encoding="utf-8") if log.is_file() else ""
print("log 有記匯率" if "29.9" in text else "log 沒記匯率")
print("log 裡有金鑰" if HIDDEN in text else "log 沒有金鑰")
print("印出來的有金鑰" if HIDDEN in out.getvalue() else "印出來的沒有金鑰")
