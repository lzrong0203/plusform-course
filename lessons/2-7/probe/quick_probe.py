# check 用（學員不用看）：在暫存資料夾的帳本最上層放一個 .env（一把 check 自己的假金鑰），
# 把 httpx 真的連線換成假的練習站（金鑰對了才回答），跑學員的 quick.py：看它有沒有自己讀 .env。不打真網路、不開練習站。
import os
import runpy
from pathlib import Path

import httpx

CHECK_KEY = "check-key-7788"
src = Path("quick.py").read_text(encoding="utf-8")
print("程式裡寫死了金鑰" if "pypy-fake-key-" in src else "程式裡沒有寫死金鑰")
Path("../../.env").write_text(f"RATE_KEY={CHECK_KEY}\n", encoding="utf-8")
os.environ.pop("RATE_KEY", None)
os.environ.pop("PYTHON_DOTENV_DISABLED", None)
seen = []


def fake(self, request):
    seen.append(request.headers.get("Authorization", ""))
    if request.headers.get("Authorization") != f"Bearer {CHECK_KEY}":
        return httpx.Response(401, request=request)
    return httpx.Response(200, json=[{"date": "2026-12-05", "base": "JPY", "quote": "TWD", "rate": 0.2077}], request=request)


httpx.HTTPTransport.handle_request = fake
try:
    runpy.run_path(str(Path("quick.py").resolve()), run_name="__main__")
except Exception as exc:
    print("跑到一半出錯：", type(exc).__name__)
print("讀到 .env 的金鑰" if f"Bearer {CHECK_KEY}" in seen else "401：沒讀到 .env 的金鑰")
