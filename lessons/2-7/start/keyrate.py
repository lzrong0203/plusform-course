# 2-7：課程準備的函式（不用改）。跟練習匯率站要匯率。
#   金鑰放在請求的標頭（headers）裡送出去，不放在網址上（網址常常會被印進錯誤訊息和 log）。
URL = "http://127.0.0.1:8207/rates"


def fetch_rate(client, base, key):
    """跟練習匯率站要「1 單位 base 換多少台幣」；key 是金鑰。狀態碼不是 2 開頭，就丟出 httpx.HTTPStatusError。"""
    r = client.get(URL, params={"base": base, "quotes": "TWD"}, headers={"Authorization": f"Bearer {key}"}, timeout=5)
    r.raise_for_status()
    return r.json()[0]["rate"]
