# 2-10 用到的概念

這課的示範、起點檔、正確版（`reference/`）、參考答案，只能用到下面這些概念。
老師端的 `tools/validate_lesson.py` 會用 Python 的 ast 模組粗略檢查；比 2-10 晚才教的概念，一定要標成「例外」並寫理由，validate 會把例外列出來。

## 可以用的概念

- 註解
- print
- 變數
- 資料型別（`None`、`is not None`、`is None`）
- 數字運算（`sum`）
- 字串操作（f-string、切片 `row["日期"][5:7]`）
- 函式呼叫（`int()`、`reversed()`、`input()`）
- input（`ask` 一題一題問：1-2 教過）
- 比較與邏輯（`!=`、`==`、assert）
- if（`if args.cmd == "add": … elif …`）
- while（只用到 `continue`：report 跳過不是這個月的那一筆，1-10 教過）
- for
- list
- tuple 與 set（測試檔的 `*args: str`：收進來的是 tuple，1-14 教過）
- dict（`totals.get(category, 0)`、`csv.DictReader` 讀出來的一列）
- 函式定義（`main()`、`return`）
- 預設值與關鍵字參數（`report(month=None)`、`add_argument("amount", type=int, help="金額")`）
- 型別提示（`amount: int`、`-> None`、`list[dict[str, str]]`、`int | None`、`totals: dict[str, int] = {}`：1-20 教過，這一課用 mypy 檢查它）
- 模組與 import（`import csv`、`subprocess`、`shutil`、`from pathlib import Path`、`from datetime import date`）
- 檔案讀寫（`with open(..., "a", encoding="utf-8", newline="")`）
- 例外處理（`try`／`except FileNotFoundError`）
- class（`parser.add_subparsers()`、`sub.add_parser()` 這種物件和它的方法：1-24 教過）
- CSV 與 JSON（`csv.DictReader`、`csv.writer`：2-4 教過）
- 命令列參數（argparse：2-9 教過）
- 環境變數（測試檔的 `dict(os.environ, PYTHONIOENCODING="utf-8")`：2-7 教過）

`*.txt` 是對答，`seal.md` 是自評的表單，`需求單.md` 是第③圈的需求，都不在檢查範圍。
課程準備、學員不用看懂的：`tests/test_last.py`（第③圈的需求，用 subprocess 真的打一次 `last 餐飲`）、`entries.csv`（範例帳）、`ledger_b.py`（範例示意：課程準備的壞版本，第③圈對照用；跟正確版只差 `last` 那幾行）。
`tests/test_cli.py` 是 2-9 的測試搬過來、多一個 `test_ask`；第②圈學員只改 `subprocess.run(...)` 那一行的 `check`（`*args`、`subprocess.CompletedProcess[str]` 這些寫法不用看懂）。
`probe/` 是 check 用的小程式（學員不用看；用 subprocess 跑學員的 ledger.py、用帳本 .venv 的 ruff、mypy、pytest 檢查，用了 tempfile、re，不在學員的範圍）。
ruff、mypy 是檢查工具，不是 Python 的概念：`uv add --dev ruff mypy` 裝進帳本（跟 2-3 裝 pytest 一樣）。
