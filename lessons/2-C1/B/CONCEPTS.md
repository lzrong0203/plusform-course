# 2-C1 用到的概念

檢核站 5（卷 B）只考第 2 級 2-1～2-5 教過的東西，重點在 2-3（pytest：讀報告、找假測試、寫測試）和 2-5（SQL 的 GROUP BY）；2-4 的 CSV、千分位當成題目的材料。卷 A、卷 B（`B/`）、正確版、壞版本、老師的標準測試、矯正包練習（`practice/`）都只能用到下面這些概念。
老師端的 `tools/validate_lesson.py` 會用 Python 的 ast 模組粗略檢查。

## 可以用的概念

- 註解
- print
- 變數
- 資料型別（`None`：金額空白存成 NULL，Python 讀出來是 None；`True`、`False`）
- 數字運算（`//`、`+=`）
- 字串操作（f-string、`" | ".join(...)`、`startswith`、`read_text`）
- 函式呼叫（`int(...)`、`sorted(..., key=str)`、`sqlite3.connect(...)`）
- 比較與邏輯（assert；`is True`、`>=`）
- while（`continue`：1-10 和迴圈一起教過，卷 B 的壞版本 trip_m1 用它）
- if
- for
- list
- 推導式與 zip（課程準備的 run_sql.py、check 用的 probe 裡的 `" | ".join(c[0] for c in ...)`）
- tuple 與 set（`(d, item, cat, amount, note)` 交給 execute 的值；practice 的一筆運動紀錄）
- dict（`csv.DictReader` 的每一列）
- 函式定義（`def test_…():`；`@pytest.mark.parametrize(...)` 掛在 def 上面的 @ 那一行，2-3 教過）
- 預設值與關鍵字參數（`encoding="utf-8"`、`newline=""`、`ids=[...]`、`key=str`）
- 模組與 import（`import pytest`、`from trip import trip_left`、`pytest.main([__file__])`、`if __name__ == "__main__":`）
- 例外處理（`raise ValueError(...)`；`with pytest.raises(ValueError):`）
- 檔案讀寫（`with open(..., encoding="utf-8")`、`Path(__file__).parent`）
- class（`con.execute(...)`、`cur.fetchall()` 這種物件和它的方法：1-24 教過）
- CSV 與 JSON（`csv.DictReader`：2-4）
- SQLite（`sqlite3.connect(":memory:")`、`execute` 用問號交值、`executemany`、`complete_statement`；SQL 的 CREATE TABLE、INSERT、SELECT、WHERE、LIKE、GROUP BY、SUM、IS NOT NULL：2-5）

`read.txt` 是對答（裡面的程式和 pytest 報告不跑），`group.sql` 是 SQL 檔（不是 Python），都不在 ast 檢查範圍；它們也只用上面這些概念。
`run_sql.py` 是課程準備的小工具（把 entries.csv 放進只在記憶體裡的資料表、跑 .sql 檔），不用改。`entries.csv` 是課程編的假資料。`probe/` 是 check 用的小程式（學員不用看）。
pytest 是 2-3 用 `uv add --dev pytest` 裝進帳本的（帳本沒有的話，先照 2-3 裝好）。
