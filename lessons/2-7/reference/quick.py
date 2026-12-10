# 2-7 第②圈（正確版）：查日圓。金鑰不寫在程式裡，從 .env 的 RATE_KEY 讀。
import os

import httpx
from dotenv import load_dotenv

from keyrate import fetch_rate

load_dotenv()

with httpx.Client() as client:
    rate = fetch_rate(client, "JPY", os.getenv("RATE_KEY"))
print("1 日圓 =", rate, "台幣")
