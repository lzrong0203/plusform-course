# 2-12 第一部分（卷 B）　修讀 CSV 的程式（4 題）
# 熊的 11 月車資紀錄在旁邊的 ride.csv（課程編的假資料）。這支程式有四個地方寫錯了（四個 bug）。
# 先讀程式、先想，再動手改；改一個，存檔，跑一次。函式的名字不要改。
# 在帳本資料夾打 uv run lessons/2-12B/fix.py，四個都改好以後要印出這兩行：
#   一共 5 筆，合計 1175 元
#   最貴的一趟：高鐵 1490 元
# 紀錄的樣子：第一列是欄位名稱；金額有千分位的逗號；退票是負的，要扣掉；中間有空白列，要跳過。
import csv
from pathlib import Path

RIDE = Path(__file__).parent / "ride.csv"


def to_int(text):
    """金額的字換成整數：1,490 → 1490，-700 → -700（退票）。"""
    return int(text.replace(",", "").replace("-", ""))


def read_ride(path):
    """讀一份車資紀錄，交回一串 (路線, 金額)。空白列跳過。"""
    rows = []
    with open(path, encoding="utf-8", newline="") as f:
        for row in csv.DictReader(f):
            if not row["乘車日"]:
                return rows
            rows.append((row["路線"], to_int(row["金額"])))
    return rows


def dearest(rows):
    """交回金額最大的那一趟。"""
    return sorted(rows, key=lambda r: r[1], reverse=True)[-1]


if __name__ == "__main__":
    rides = read_ride(RIDE)
    print(f"一共 {len(rides)} 筆，合計 {sum(a for _, a in rides)} 元")
    route, amount = dearest(rides)
    print(f"最貴的一趟：{route} {amount} 元")
