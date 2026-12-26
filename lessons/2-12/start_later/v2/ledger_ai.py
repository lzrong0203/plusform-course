# 2-12 熊的帳本：記一筆、列出來、算合計、匯出月報、一題一題問、查分類最後一筆。
import argparse
import csv
from collections.abc import Iterable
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


def category_totals(rows: Iterable[dict[str, str]]) -> dict[str, int]:
    totals: dict[str, int] = {}
    for row in rows:
        totals[row["分類"]] = totals.get(row["分類"], 0) + int(row["金額"])
    return totals


def report(month: int | None = None) -> None:
    totals = category_totals(
        row for row in load() if month is None or int(row["日期"][5:7]) == month
    )
    for category, total in totals.items():
        print(category, total)
    print("合計", sum(totals.values()))


def parse_year_month(value: str) -> str:
    try:
        date.fromisoformat(f"{value}-01")
    except ValueError as exc:
        raise argparse.ArgumentTypeError("請用 YYYY-MM 格式，例如 2026-11") from exc
    return value


def export(year_month: str) -> None:
    totals = category_totals(
        row for row in load() if row["日期"].startswith(f"{year_month}-")
    )
    if not totals:
        print(f"{year_month} 沒有帳")
        return

    path = DATA.with_name(f"report-{year_month}.csv")
    # 加上 UTF-8 BOM，讓 Windows 版 Excel 直接開啟時能辨識中文。
    with path.open("w", encoding="utf-8-sig", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["分類", "合計"])
        writer.writerows(sorted(totals.items(), key=lambda item: item[1], reverse=True))
        writer.writerow(["總計", sum(totals.values())])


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
    p_export = sub.add_parser("export", help="匯出月報 CSV")
    p_export.add_argument("year_month", type=parse_year_month, metavar="YYYY-MM")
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
    elif args.cmd == "export":
        export(args.year_month)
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
