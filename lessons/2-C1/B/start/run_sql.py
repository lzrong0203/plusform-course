# 課程準備的小工具（不用改）：把旁邊的 entries.csv 放進一個只在記憶體裡的資料表 entries，
#   再把一個 .sql 檔交給它跑，印出查到的每一列。
#   用法（在帳本資料夾）：uv run lessons/2-C1B/run_sql.py group.sql
import csv
import sqlite3
import sys
from pathlib import Path

HERE = Path(__file__).parent


def load_csv(con, csv_path):
    con.execute("CREATE TABLE entries (date TEXT, item TEXT, category TEXT, amount INTEGER, note TEXT)")
    with open(csv_path, encoding="utf-8", newline="") as f:
        for row in csv.DictReader(f):
            amount = int(row["金額"]) if row["金額"] else None
            con.execute("INSERT INTO entries VALUES (?, ?, ?, ?, ?)", (row["日期"], row["項目"], row["分類"], amount, row["備註"]))


def main(name):
    con = sqlite3.connect(":memory:")
    load_csv(con, HERE / "entries.csv")
    sql = (HERE / name).read_text(encoding="utf-8-sig")
    buf = ""
    for line in sql.splitlines(keepends=True):
        buf += line
        if sqlite3.complete_statement(buf):
            show(con.execute(buf))
            buf = ""
    rest = "".join(ln for ln in buf.splitlines(keepends=True) if not ln.strip().startswith("--")).strip()
    if rest:
        # 最後一條沒寫分號：照樣跑（交卷時 check 也照樣跑），再提醒一聲
        show(con.execute(rest))
        print("（提醒：SQL 最後少了分號 ;，這次照樣跑了，記得補上）")
    if not "".join(ln for ln in sql.splitlines() if not ln.strip().startswith("--")).strip():
        print("（還沒寫 SQL）")
    con.close()


def show(cur):
    if cur.description:
        print(" | ".join(c[0] for c in cur.description))
        for row in cur.fetchall():
            print(" | ".join(str(v) for v in row))


main(sys.argv[1] if len(sys.argv) > 1 else "group.sql")
