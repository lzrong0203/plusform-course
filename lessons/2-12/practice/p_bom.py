# 矯正包練習：檔案開頭看不見的 BOM，讓第一欄的名字變了（2-4 第①圈 對帳單）
# 先不要跑。在紙上寫下：用 utf-8 讀，第一欄的名字會多什麼？「讀得到日期嗎」是 True 還是 False？
# 打 uv run lessons/2-12/practice/p_bom.py 對答案；再改 ENCODING，跑到 True。
import csv
from pathlib import Path

ENCODING = "utf-8"

path = Path(__file__).parent / "p_bom.csv"
path.write_text("日期,金額\n2026-12-01,45\n", encoding="utf-8-sig")   # 像銀行下載的檔：開頭有 BOM
with open(path, encoding=ENCODING, newline="") as f:
    row = next(csv.DictReader(f))
path.unlink()   # 練習用的檔，讀完就刪掉
print(list(row))
print("讀得到日期嗎：", "日期" in row)
