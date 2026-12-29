# 3-2 用到的概念

這課的起點檔、正確版（`reference/`）、課程準備的程式，只能用到下面這些概念。
老師端的 `tools/validate_lesson.py` 會用 Python 的 ast 模組粗略檢查；比 3-2 晚才教的概念，一定要標成「例外」並寫理由，validate 會把例外列出來。

## 可以用的概念

- 註解
- print（`end=" "`）
- 變數
- 資料型別（`None`、`is None`）
- 數字運算（`sum`、`/`）
- 字串操作（f-string、`:.0%`、切片 `row["日期"][:7]`、`splitlines`、`replace`）
- input（ledger.py 的 `ask`）
- 函式呼叫
- 比較與邏輯（`!=`、`and`、`in`、`is not None`、assert）
- if
- while（`continue` 跳過不是這個月的）
- for
- list
- tuple 與 set
- dict（`totals.get(category, 0)`、`items()`）
- 推導式與 zip（`all(...)`、`any(...)`）
- 函式定義
- 預設值與關鍵字參數
- 型別提示與 lambda
- 模組與 import（`csv`、`argparse`、`subprocess`、`tempfile`、`from pathlib import Path`）
- 例外處理（`try`／`except`）
- 檔案讀寫（`with open(...)`、`Path`）
- class（`parser.add_subparsers()` 這種物件和它的方法：1-24 教過）
- CSV 與 JSON（`csv.DictReader`：2-4 教過）
- 環境變數（`os.environ`：2-7 教過）
- 命令列參數（`argparse`：2-9 教過）

學員要寫的只有 `ledger.py` 的 `report()`、`main()` 一行，和 `test_report.py` 的一個測試。`*.txt` 是對答，`ai_merge.md` 是自評的表單，都不在檢查範圍。
課程準備、學員不用看懂的：`look.py`（check 用，讀 my-ledger）、`setup/make_my_ledger.py`、`reference/look.py`、`conftest.py`。
範例示意：`wrong_merge.py`（合併時只留 main 那一邊）；`to_my_ledger/ai_ledger.py`、`ai_test_report.py`（課程真的請 AI 合的那一次，交回來的原樣）。

## 可以用的指令

- git（`status`、`switch`、`branch`、`add`、`commit`、`merge`、`diff`、`log`、`reset`、`restore`、`revert`）
- uv
- cp
- cat
- cd
- printf
