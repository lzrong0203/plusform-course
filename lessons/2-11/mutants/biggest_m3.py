# 2-11 壞版本 m3（別的月份也算）：這個月每個分類，最大的一筆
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
        category = row["分類"]
        if category not in best or int(row["金額"]) > int(best[category]["金額"]):
            best[category] = row
    return best


if __name__ == "__main__":
    for category, row in biggest(load(), 12).items():
        print(row["日期"], category, row["金額"])
