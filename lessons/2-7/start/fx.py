# 2-7 第①圈：問練習匯率站，1 美元換多少台幣。練習站要金鑰才回答。
# 先開練習站：另一個終端機打 uv run lessons/2-7/rate_server.py
import os

import httpx

from keyrate import fetch_rate

# 換你寫：這一行換成 load_dotenv()，上面 import 也要加一行
key = os.getenv("RATE_KEY")
with httpx.Client() as client:
    rate = fetch_rate(client, "USD", key)
print("1 美元 =", rate, "台幣")
