# 矯正包練習：金額空白的不算，要寫 IS NOT NULL；寫「大於 0」會連退款一起跳過（2-5 第①圈、第③圈）
# 下面三條 SQL 只差在 WHERE。先不要跑，在紙上寫下每一條印出幾列、娛樂和醫療各是多少。
# 寫好打 uv run lessons/2-C1/practice/p_null.py 對答案：哪一條才是「金額空白的不算、退款要扣掉」？
import sqlite3

ROWS = [("2026-12-01", "電影", "娛樂", 300), ("2026-12-05", "電影退票", "娛樂", -300), ("2026-12-06", "展覽", "娛樂", 250),
        ("2026-12-08", "掛號", "醫療", None), ("2026-12-09", "便當", "餐飲", 110)]
SQLS = [
    "SELECT category, SUM(amount) FROM entries GROUP BY category;",
    "SELECT category, SUM(amount) FROM entries WHERE amount > 0 GROUP BY category;",
    "SELECT category, SUM(amount) FROM entries WHERE amount IS NOT NULL GROUP BY category;",
]

con = sqlite3.connect(":memory:")
con.execute("CREATE TABLE entries (date TEXT, item TEXT, category TEXT, amount INTEGER)")
con.executemany("INSERT INTO entries VALUES (?, ?, ?, ?)", ROWS)
for k, sql in enumerate(SQLS, start=1):
    print(f"第 {k} 條：{sql}")
    for row in con.execute(sql).fetchall():
        print("   ", " | ".join(str(v) for v in row))
