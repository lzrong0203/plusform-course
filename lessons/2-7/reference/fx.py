# 2-7 第①圈（正確版）：問練習匯率站，1 美元換多少台幣。金鑰從 .env 的 RATE_KEY 讀。
import os

import httpx
from dotenv import load_dotenv

from keyrate import fetch_rate

load_dotenv()

key = os.getenv("RATE_KEY")
with httpx.Client() as client:
    rate = fetch_rate(client, "USD", key)
print("1 美元 =", rate, "台幣")
