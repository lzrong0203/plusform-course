# 矯正包練習：DictReader 用第一列當欄位名稱，交回來的已經沒有那一列（2-4 第①圈 csv 存帳、讀帳）
# 先不要跑。在紙上寫下三個 print 各印出什麼，再打 uv run lessons/2-12/practice/p_header.py 對答案。
import csv

LINES = ["日期,分類,金額", "2026-12-01,早餐,45", "2026-12-02,書店,250", "2026-12-03,午餐,95"]

rows = list(csv.DictReader(LINES))
print(len(rows))
print(rows[0]["分類"])
print(sum(int(row["金額"]) for row in rows[1:]))   # 少算了哪一筆？
