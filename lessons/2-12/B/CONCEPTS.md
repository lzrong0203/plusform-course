# 2-12（卷 B）用到的概念

卷 B 只換考卷，用到的概念跟卷 A 一樣，每一題考的東西也跟卷 A 同一題一樣（卷 A 的 [CONCEPTS.md](../CONCEPTS.md)）。

## 可以用的概念

- 註解
- print
- 變數
- 資料型別（`None`、`is None`）
- 數字運算（`sum`）
- 字串操作（f-string、切片 `row["日期"][:7]`、`replace`、`isdigit`、`join`）
- input（v2 的 `ask`：1-2 教過）
- 函式呼叫
- 比較與邏輯（assert、`and`、`in`、`is not None`）
- if
- while（`break`、`continue`：1-10 教過）
- for（練習檔的 for … else：四道都過才印）
- list（切片 `rows[1:]`、`rows[:-1]`）
- tuple 與 set
- dict（`totals.get(category, 0)`、`items()`、`csv.DictReader` 讀出來的一列）
- 推導式與 zip（`sum(a for _, a in card)`）
- 函式定義（`def test_…():`、return、docstring）
- 預設值與關鍵字參數（`encoding="utf-8-sig"`、`reverse=True`、`check=False`）
- 型別提示與 lambda（`list[list[str]] | None`、`sorted(..., key=lambda r: r[1])`）
- 模組與 import（`import csv`、`import re`、`from pathlib import Path`、`import pytest`）
- 例外處理（`raise ValueError(...)`、`try`／`except`、`with pytest.raises(ValueError):`）
- 檔案讀寫（`with open(...)`、`Path(__file__).parent`、`exists()`）
- class（`f.read()`、`parser.add_subparsers()` 這種物件和它的方法：1-24 教過）
- CSV 與 JSON（`csv.DictReader`、`csv.writer`：2-4 教過）
- 呼叫網路 API（練習檔的 `httpx.HTTPError`：2-6 教過）
- 環境變數（測試檔的 `dict(os.environ, …)`：2-7 教過）
- 命令列參數（argparse：2-9 教過）

`read.txt` 是對答（裡面的程式和報告不跑），`REVIEW.md`、`需求單.md` 是自評和需求單，都不在檢查範圍。
`probe/` 是 check 用的小程式（學員不用看）；`ride.csv` 是課程編的假資料。
