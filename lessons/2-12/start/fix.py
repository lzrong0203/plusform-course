# 2-12 第一部分（卷 A）　修讀 CSV 的程式（4 題）
# 熊的 12 月信用卡帳單在旁邊的 card.csv（課程編的假資料）。這支程式有四個地方寫錯了（四個 bug）。
# 先讀程式、先想，再動手改；改一個，存檔，跑一次。函式的名字不要改。
# 在帳本資料夾打 uv run lessons/2-12/fix.py，四個都改好以後要印出這兩行：
#   一共 5 筆，合計 2115 元
#   最大的一筆：手機殼 1250 元
# 帳單的樣子：第一列是欄位名稱；金額有千分位的逗號；退款是負的，要扣掉；中間有空白列，要跳過。
import csv
from pathlib import Path

CARD = Path(__file__).parent / "card.csv"


def to_int(text):
    """金額的字換成整數：1,250 → 1250，-350 → -350（退款）。"""
    digits = ""
    for c in text:
        if c.isdigit():
            digits += c
    return int(digits)


def read_card(path):
    """讀一份帳單，交回一串 (項目, 金額)。空白列跳過。"""
    rows = []
    with open(path, encoding="utf-8", newline="") as f:
        for row in csv.DictReader(f):
            if not row["消費日"]:
                break
            rows.append((row["項目"], to_int(row["金額"])))
    return rows


def biggest(rows):
    """交回金額最大的那一筆。"""
    return sorted(rows, key=lambda r: r[1])[0]


if __name__ == "__main__":
    card = read_card(CARD)
    print(f"一共 {len(card)} 筆，合計 {sum(a for _, a in card)} 元")
    item, amount = biggest(card)
    print(f"最大的一筆：{item} {amount} 元")
