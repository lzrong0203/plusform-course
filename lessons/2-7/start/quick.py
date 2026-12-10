# 2-7 第②圈：熊之前為了省事寫的小程式，查日圓。金鑰直接寫在程式裡。
# 換你改：照 fx.py 的做法，改成從 .env 讀 RATE_KEY，程式裡不能再有金鑰。
import httpx

from keyrate import fetch_rate

KEY = "pypy-fake-key-0207"

with httpx.Client() as client:
    rate = fetch_rate(client, "JPY", KEY)
print("1 日圓 =", rate, "台幣")
