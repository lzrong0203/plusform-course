# 範例示意：合併時只留 main 那一邊的 ledger.py，占比不見了（影片第②圈熊存錯的那一份）。look.py 拿它試你的測試，不用改。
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
    is_new = not DATA.exists()
    with open(DATA, "a", encoding="utf-8", newline="") as f:
        writer = csv.writer(f)
        if is_new:  # 還沒有帳本檔：先寫欄位名稱
            writer.writerow(["日期", "分類", "金額"])
        writer.writerow([today, category, amount])
    print(f"記好了：{today} {category} {amount} 元")


def show_list() -> None:
    for row in load():
        print(row["日期"], row["分類"], row["金額"])


def report(year_month: str | None = None) -> None:
    rows = load()
    totals: dict[str, int] = {}
    for row in rows:
        if year_month is not None and row["日期"][:7] != year_month:
            continue  # 有給月份：年和月都要一樣才算
        totals[row["分類"]] = totals.get(row["分類"], 0) + int(row["金額"])
    whole = sum(totals.values())
    for category, total in totals.items():
        print(category, total)
    if year_month is not None:
        print(year_month, end=" ")  # 寫清楚是哪一年哪個月
    print("合計", sum(totals.values()))


def export(year_month: str) -> None:
    totals: dict[str, int] = {}
    for row in load():
        if row["日期"][:7] == year_month:  # 年和月都要一樣
            totals[row["分類"]] = totals.get(row["分類"], 0) + int(row["金額"])
    if not totals:
        print(f"{year_month} 沒有帳")
        return
    rows = sorted(totals.items(), key=lambda pair: pair[1], reverse=True)
    path = DATA.parent / f"report-{year_month}.csv"
    # utf-8-sig：用 Excel 點兩下打開，中文才看得懂（2-4）
    with open(path, "w", encoding="utf-8-sig", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["分類", "合計"])
        writer.writerows(rows)
        writer.writerow(["總計", sum(totals.values())])
    print(f"存好了：{path.name}")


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
    p_report.add_argument("--month", help="只算這個月，寫成 2026-11")
    p_export = sub.add_parser("export", help="匯出一個月的月報 CSV")
    p_export.add_argument("month", help="哪一個月，寫成 2026-11")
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
        export(args.month)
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
