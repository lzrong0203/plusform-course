# 2-9 帳本的命令列版：打一行指令，記一筆、列出來、算各分類合計。
# 正確版：第①圈的三個子指令、第②圈的 required=True、第③圈的 --month（type=int、choices）。
import argparse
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
    parser = argparse.ArgumentParser(description="帳本")
    sub = parser.add_subparsers(dest="cmd", required=True)
    p_add = sub.add_parser("add", help="記一筆")
    p_add.add_argument("amount", type=int, help="金額")
    p_add.add_argument("category", help="分類")
    sub.add_parser("list", help="列出每一筆")
    p_report = sub.add_parser("report", help="各分類合計")
    p_report.add_argument("--month", type=int, choices=range(1, 13), help="只算這個月（1 到 12）")
    args = parser.parse_args()
    if args.cmd == "add":
        add(args.amount, args.category)
    elif args.cmd == "list":
        show_list()
    elif args.cmd == "report":
        report(args.month)


if __name__ == "__main__":
    main()
