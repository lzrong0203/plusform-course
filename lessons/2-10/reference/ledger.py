# 2-10 帳本的命令列版：記一筆、列出來、算合計、一題一題問，再加上 last（這個分類最後一筆）。
# 正確版：第①圈修完 ruff 的警告、排好版、補上型別提示（ask 把金額轉成 int 才交給 add）；第③圈的 last（沒有這個分類也不會當掉）。
import argparse
import csv
from datetime import date
from pathlib import Path

DATA = Path(__file__).parent / "entries.csv"  # 帳就記在 ledger.py 旁邊的 entries.csv


def load() -> list[dict[str, str]]:
    try:
        with open(DATA, encoding="utf-8", newline="") as f:
            return list(csv.DictReader(f))
    except FileNotFoundError:
        return []  # 還沒有帳的時候


def add(amount: int, category: str) -> None:
    today = date.today().isoformat()
    with open(DATA, "a", encoding="utf-8", newline="") as f:
        csv.writer(f).writerow([today, category, amount])
    print(f"記好了：{today} {category} {amount} 元")


def show_list() -> None:
    for row in load():
        print(row["日期"], row["分類"], row["金額"])


def report(month: int | None = None) -> None:
    rows = load()
    totals: dict[str, int] = {}
    for row in rows:
        if month is not None and int(row["日期"][5:7]) != month:
            continue  # 有給月份：不是那個月的不算
        totals[row["分類"]] = totals.get(row["分類"], 0) + int(row["金額"])
    for category, total in totals.items():
        print(category, total)
    print("合計", sum(totals.values()))


def ask() -> None:
    amount = input("金額：")
    category = input("分類：")
    add(int(amount), category)


def last(category: str) -> dict[str, str] | None:
    for row in reversed(load()):
        if row["分類"] == category:
            return row
    return None  # 沒有這個分類的帳


def main() -> None:
    parser = argparse.ArgumentParser(description="帳本")
    sub = parser.add_subparsers(dest="cmd", required=True)
    p_add = sub.add_parser("add", help="記一筆")
    p_add.add_argument("amount", type=int, help="金額")
    p_add.add_argument("category", help="分類")
    sub.add_parser("list", help="列出每一筆")
    p_report = sub.add_parser("report", help="各分類合計")
    p_report.add_argument(
        "--month", type=int, choices=range(1, 13), help="只算這個月（1 到 12）"
    )
    sub.add_parser("ask", help="一題一題問")
    p_last = sub.add_parser("last", help="這個分類最後一筆")
    p_last.add_argument("category", help="分類")
    args = parser.parse_args()
    if args.cmd == "add":
        add(args.amount, args.category)
    elif args.cmd == "list":
        show_list()
    elif args.cmd == "report":
        report(args.month)
    elif args.cmd == "ask":
        ask()
    elif args.cmd == "last":
        row = last(args.category)
        if row is None:
            print(f"還沒有「{args.category}」的帳")
        else:
            print(row["日期"], row["分類"], row["金額"])


if __name__ == "__main__":
    main()
