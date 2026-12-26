# 2-12 第一部分（卷 A）　正確版：to_int 只拿掉逗號、read_card 用 utf-8-sig 讀、空白列 continue、最大的一筆拿排好的最後一個
import csv
from pathlib import Path

CARD = Path(__file__).parent / "card.csv"


def to_int(text):
    """金額的字換成整數：1,250 → 1250，-350 → -350（退款）。"""
    return int(text.replace(",", ""))


def read_card(path):
    """讀一份帳單，交回一串 (項目, 金額)。空白列跳過。"""
    rows = []
    with open(path, encoding="utf-8-sig", newline="") as f:
        for row in csv.DictReader(f):
            if not row["消費日"]:
                continue
            rows.append((row["項目"], to_int(row["金額"])))
    return rows


def biggest(rows):
    """交回金額最大的那一筆。"""
    return sorted(rows, key=lambda r: r[1])[-1]


if __name__ == "__main__":
    card = read_card(CARD)
    print(f"一共 {len(card)} 筆，合計 {sum(a for _, a in card)} 元")
    item, amount = biggest(card)
    print(f"最大的一筆：{item} {amount} 元")
