# 矯正包練習：金鑰寫進檔案，就跟貼在外面一樣；看改動時，找「誰把 key 寫出去」（2-7 第②圈 金鑰寫在程式裡，會被誰看到）
# 先不要跑。在紙上寫下：三個函式，哪一個會讓金鑰出現在 log 裡？
# 打 uv run lessons/2-12/practice/p_log.py 對答案；再改那個函式，跑到印出「log 裡沒有金鑰」。
KEY = "demo-key-123"   # 假的金鑰，練習用
log = []


def ask_rate(key):
    log.append("問了一次匯率")
    return 31.5 if key else None


def save_rate(rate):
    log.append(f"USD {rate}")


def note_failure(url, key):
    log.append(f"沒問到：{url}?key={key}")


save_rate(ask_rate(KEY))
note_failure("/rate", KEY)
for line in log:
    print(line)
print("log 裡有金鑰！" if any(KEY in line for line in log) else "log 裡沒有金鑰")
