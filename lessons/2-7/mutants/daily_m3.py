# 壞版本（check 用，學員不用看）：沒設會報錯，可是訊息沒說少了哪一個名字
import os
from datetime import datetime

import httpx
from dotenv import load_dotenv

from keyrate import fetch_rate


def get_key():
    """從環境變數 RATE_KEY 讀金鑰；沒設（或是空的）就報錯，說清楚要去哪裡設。"""
    key = os.getenv("RATE_KEY")
    if not key:
        raise RuntimeError("找不到金鑰，請先設定")
    return key


def daily_rate(client, log_file="fx.log"):
    """查 1 美元換多少台幣，並在 log 記一行（時間、幣別、匯率），不寫金鑰。"""
    rate = fetch_rate(client, "USD", get_key())
    with open(log_file, "a", encoding="utf-8") as f:
        f.write(f"{datetime.now():%Y-%m-%d %H:%M} 查 USD → TWD {rate}\n")
    return rate


if __name__ == "__main__":
    load_dotenv()
    with httpx.Client() as client:
        print("1 美元 =", daily_rate(client), "台幣")
