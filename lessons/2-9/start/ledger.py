# 2-9 帳本的命令列版：打一行指令，記一筆、列出來、算各分類合計。
# 上面四個函式已經寫好；第①圈要做的，是在最下面的 main() 用 argparse 接上 add、list、report 三個子指令。
import csv
from datetime import date
from pathlib import Path

DATA = Path(__file__).parent / "entries.csv"   # 帳就記在 ledger.py 旁邊的 entries.csv


def load():
    with open(DATA, encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def add(amount, category):
    today = date.today().isoformat()
    with open(DATA, "a", encoding="utf-8", newline="") as f:
        csv.writer(f).writerow([today, category, amount])
    print(f"記好了：{today} {category} {amount} 元")


def show_list():
    for row in load():
        print(row["日期"], row["分類"], row["金額"])


def report(month=None):
    totals = {}
    for row in load():
        if month is not None and int(row["日期"][5:7]) != month:
            continue   # 有給月份：不是那個月的不算
        totals[row["分類"]] = totals.get(row["分類"], 0) + int(row["金額"])
    for category, total in totals.items():
        print(category, total)
    print("合計", sum(totals.values()))


def main():
    # 第①圈：在這裡用 argparse 做出 add、list、report 三個子指令（README 第 1 節有一步一步的寫法）
    pass


if __name__ == "__main__":
    main()
