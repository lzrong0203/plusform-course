# 範例示意：課程準備的另一份 last，第③圈對照用（不是 AI 交的，不要照抄）。
# 用法（先按存檔點）：cp lessons/2-10/ledger_b.py lessons/2-10/ledger.py，看完用 git restore lessons/2-10/ledger.py 換回來。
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


def last(category: str) -> dict[str, str]:
    for row in reversed(load()):
        if row["分類"] == category:
            return row
    return None  # type: ignore[return-value]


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
        print(row["日期"], row["分類"], row["金額"])


if __name__ == "__main__":
    main()
