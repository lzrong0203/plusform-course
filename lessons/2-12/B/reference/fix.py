# 2-12 第一部分（卷 B）　正確版：to_int 只拿掉逗號、read_ride 用 utf-8-sig 讀、空白列 continue、最貴的一趟拿排好的第一個
import csv
from pathlib import Path

RIDE = Path(__file__).parent / "ride.csv"


def to_int(text):
    """金額的字換成整數：1,490 → 1490，-700 → -700（退票）。"""
    return int(text.replace(",", ""))


def read_ride(path):
    """讀一份車資紀錄，交回一串 (路線, 金額)。空白列跳過。"""
    rows = []
    with open(path, encoding="utf-8-sig", newline="") as f:
        for row in csv.DictReader(f):
            if not row["乘車日"]:
                continue
            rows.append((row["路線"], to_int(row["金額"])))
    return rows


def dearest(rows):
    """交回金額最大的那一趟。"""
    return sorted(rows, key=lambda r: r[1], reverse=True)[0]


if __name__ == "__main__":
    rides = read_ride(RIDE)
    print(f"一共 {len(rides)} 筆，合計 {sum(a for _, a in rides)} 元")
    route, amount = dearest(rides)
    print(f"最貴的一趟：{route} {amount} 元")
