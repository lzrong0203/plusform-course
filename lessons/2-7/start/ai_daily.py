# 範例示意：課程準備的一份「AI 寫的」daily.py（第③圈驗收用，跟影片裡的一樣）。
# 沒開 GitHub 帳號的同學，在帳本資料夾打：cp lessons/2-7/ai_daily.py lessons/2-7/daily.py
import os
from datetime import datetime

import httpx
from dotenv import load_dotenv

from keyrate import fetch_rate

load_dotenv()


def get_key():
    """從環境變數 RATE_KEY 讀金鑰；沒設就報錯。"""
    key = os.getenv("RATE_KEY")
    if not key:
        raise RuntimeError("找不到環境變數 RATE_KEY：請在帳本最上層的 .env 加一行 RATE_KEY=你的金鑰")
    return key


def daily_rate(client, log_file="fx.log"):
    """查 1 美元換多少台幣，並在 log 記一行，方便之後查是哪一次出問題。"""
    key = get_key()
    rate = fetch_rate(client, "USD", key)
    with open(log_file, "a", encoding="utf-8") as f:
        f.write(f"{datetime.now():%Y-%m-%d %H:%M} 用金鑰 {key} 查 USD → TWD {rate}\n")
    return rate


if __name__ == "__main__":
    with httpx.Client() as client:
        print("1 美元 =", daily_rate(client), "台幣")
