# 矯正包練習：GROUP BY 查每一類的合計；WHERE 挑出那個月（2-5 第①圈）
# 下面是熊的運動紀錄（每一筆：日期、運動、分鐘）。把 SQL 那一行改成：
#   列出 2026 年 12 月，每一種運動加起來幾分鐘（第一欄運動，第二欄合計）。
# 先在紙上算好答案（跑步、瑜伽各幾分鐘），再打 uv run lessons/2-C1/practice/p_group.py 對答案。
import sqlite3

ROWS = [("2026-11-28", "跑步", 30), ("2026-12-01", "跑步", 40), ("2026-12-03", "瑜伽", 50),
        ("2026-12-05", "跑步", 25), ("2026-12-07", "瑜伽", 45), ("2027-01-02", "跑步", 20)]

SQL = "SELECT kind, minutes FROM workouts;"   # 改這一行

con = sqlite3.connect(":memory:")
con.execute("CREATE TABLE workouts (date TEXT, kind TEXT, minutes INTEGER)")
con.executemany("INSERT INTO workouts VALUES (?, ?, ?)", ROWS)
for row in con.execute(SQL).fetchall():
    print(" | ".join(str(v) for v in row))
