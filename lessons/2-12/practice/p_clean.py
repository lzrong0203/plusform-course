# 矯正包練習：千分位拿掉、負號留著；空白列跳過，後面的還要讀（2-4 第①圈 對帳單）
# 先不要跑。在紙上寫下：照現在的寫法，會印出幾筆、合計多少？
# 打 uv run lessons/2-12/practice/p_clean.py 對答案；再改 clean 和 break 那兩個地方，跑到印出「4 筆，合計 1170 元」。
TEXTS = ["1,100", "-80", "", "95", "55"]


def clean(text):
    digits = ""
    for c in text:
        if c.isdigit():
            digits += c
    return int(digits)


amounts = []
for text in TEXTS:
    if text == "":
        break
    amounts.append(clean(text))
print(f"{len(amounts)} 筆，合計 {sum(amounts)} 元")
