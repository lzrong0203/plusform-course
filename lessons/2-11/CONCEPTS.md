# 2-11 用到的概念

這課的示範、起點檔、正確版（`reference/`）、壞版本、參考答案，只能用到下面這些概念。
老師端的 `tools/validate_lesson.py` 會用 Python 的 ast 模組粗略檢查；比 2-11 晚才教的概念，一定要標成「例外」並寫理由，validate 會把例外列出來。

## 可以用的概念

- 註解
- print
- 變數
- 資料型別（`int()`、文字和數字比大小不一樣）
- 數字運算（`//`、`%`、`sum`、`min`）
- 字串操作（f-string、`:.3f`、切片 `row["日期"][5:7]`）
- 函式呼叫（`int()`、`sorted()`、`reversed()`）
- 比較與邏輯（`!=`、`>`、`not in`、`or`、assert）
- if
- while（settle 一直配到大家都結清；`continue` 跳過不是這個月的）
- for
- list（`pop()`、`append()`）
- tuple 與 set（一筆轉帳是 `(誰付, 付給誰, 金額)`）
- dict（`best[category] = row`：同一個 key 再放一次，後面的蓋掉前面的）
- 推導式與 zip（`{row["分類"]: row for row in sorted(...)}`、`zip(people, split(...))`：1-17 教過）
- 函式定義
- 預設值與關鍵字參數（`sorted(..., key=...)`、`timeit.repeat(..., number=..., repeat=3)`）
- 型別提示與 lambda（`dict[str, str]`、`lambda r: int(r["金額"])`：1-20 教過）
- 模組與 import（`csv`、`random`、`from biggest import biggest`；`timeit`：這課第一次用，標準函式庫，不用裝）
- 檔案讀寫（`with open(...)`）
- 例外處理（`raise ValueError(...)`）
- class（`rows.append`、`nets.items()` 這種物件和它的方法：1-24 教過）
- CSV 與 JSON（`csv.DictReader`：2-4 教過）

`*.txt` 是對答，`需求單.md`、`explain.md`、`取捨卡.md` 是 Markdown 的需求單和自評的表單，都不在檢查範圍。
課程準備、學員不用改的：`settle_max.py`、`settle_order.py`、`split.py`、`tests/test_settle.py`、`conftest.py`、`try_order.py`、`bench_more.py`（`timeit.repeat` 的 `globals=` 把要跑的函式和資料交給它，不用看懂）。
範例示意（課程真的請 AI 寫的，交回來的原樣，學員不用照抄）：`ai_oneline.py`、`ai_loop.py`、`ai_bench.py`（用了 `functools.partial`，不用看懂）。
`probe/` 是 check 用的小程式（學員不用看；用 subprocess 跑學員的 bench.py，用了 re，不在學員的範圍）。
