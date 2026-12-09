# check 用（學員不用看）：建一個只在記憶體裡的資料庫，放進指定的那一份帳，跑學員的 SQL 檔，
#   查到的每一列排好順序印出來（欄位名稱、列的順序不管，欄位的順序要照題目）
import csv
import sqlite3
from pathlib import Path


def load_csv(con, csv_path):
    con.execute("CREATE TABLE entries (date TEXT, item TEXT, category TEXT, amount INTEGER, note TEXT)")
    with open(csv_path, encoding="utf-8", newline="") as f:
        for row in csv.DictReader(f):
            amount = int(row["金額"]) if row["金額"] else None
            con.execute("INSERT INTO entries VALUES (?, ?, ?, ?, ?)", (row["日期"], row["項目"], row["分類"], amount, row["備註"]))


def run(name, data):
    here = Path(__file__).parent
    con = sqlite3.connect(":memory:")
    load_csv(con, here / data)
    sql = (here / name).read_text(encoding="utf-8-sig")
    body = "\n".join(ln for ln in sql.splitlines() if not ln.strip().startswith("--")).strip()
    if not body:
        print("（還沒寫 SQL）")
        return
    rows = con.execute(body).fetchall()
    for row in sorted(rows, key=str):
        print(" | ".join(str(v) for v in row).rstrip())
