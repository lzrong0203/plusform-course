# 2-11 正確版（課程準備）：這個月每個分類最大的一筆；同額留先記的那一筆
import csv
from pathlib import Path

DATA = Path(__file__).parent / "entries.csv"


def load() -> list[dict[str, str]]:
    with open(DATA, encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def biggest(rows: list[dict[str, str]], month: int) -> dict[str, dict[str, str]]:
    """交回 {分類: 那個月金額最大的那一筆}。"""
    best: dict[str, dict[str, str]] = {}
    for row in rows:
        if int(row["日期"][5:7]) != month:
            continue
        category = row["分類"]
        if category not in best or int(row["金額"]) > int(best[category]["金額"]):
            best[category] = row
    return best


if __name__ == "__main__":
    for category, row in biggest(load(), 12).items():
        print(row["日期"], category, row["金額"])
