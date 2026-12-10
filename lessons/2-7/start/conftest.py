# 課程準備：測試的時候不用真的金鑰，也不打真的網路（連練習站都不打）。
#   1. 關掉 load_dotenv()：測試不會讀到帳本的 .env（python-dotenv 官方：PYTHON_DOTENV_DISABLED=1 就不載入 .env）。
#      金鑰一律由測試自己用 monkeypatch 設一把假的。
#   2. httpx 真的要連出去時，會被這裡擋下來、直接報錯；MockTransport 的假回應不受影響。
#   （放在 lessons/2-7，pytest 才找得到同一個資料夾的 keyrate.py、daily.py）
import os

import httpx
import pytest

os.environ["PYTHON_DOTENV_DISABLED"] = "1"


@pytest.fixture(autouse=True)
def no_real_network(monkeypatch):
    def blocked(self, request):
        raise RuntimeError(f"測試打了真網路：{request.url}")
    monkeypatch.setattr(httpx.HTTPTransport, "handle_request", blocked)
