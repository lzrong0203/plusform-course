# 2-9 用到的概念

這課的示範、起點檔、正確版（`reference/`）、參考答案，只能用到下面這些概念。
老師端的 `tools/validate_lesson.py` 會用 Python 的 ast 模組粗略檢查；比 2-9 晚才教的概念，一定要標成「例外」並寫理由，validate 會把例外列出來。

## 可以用的概念

- 註解
- print
- 變數
- 資料型別（`None`、`is not None`）
- 數字運算（`sum`）
- 字串操作（f-string、切片 `row["日期"][5:7]`）
- 函式呼叫（`int()`）
- 比較與邏輯（`!=`、`in`、assert）
- if（`if args.cmd == "add": … elif …`）
- while（只用到 `continue`：report 跳過不是這個月的那一筆，1-10 教過）
- for
- list（`sys.argv` 是一個 list）
- dict（`totals.get(category, 0)`、`csv.DictReader` 讀出來的一列）
- 函式定義（`main()`）
- 預設值與關鍵字參數（`report(month=None)`、`add_argument("amount", type=int, help="金額")`）
- 模組與 import（`import sys`、`subprocess`、`shutil`、`from pathlib import Path`、`from datetime import date`）
- 檔案讀寫（`with open(..., "a", encoding="utf-8", newline="")`）
- class（`parser.add_subparsers()`、`sub.add_parser()` 這種物件和它的方法：1-24 教過）
- CSV 與 JSON（`csv.DictReader`、`csv.writer`：2-4 教過）
- 命令列參數（`import argparse`、`ArgumentParser`、`add_subparsers`、`add_argument`、`parse_args`：這一課教的，concept_map 把 argparse 算成 2-9）

`*.txt` 是對答，`seal.md`、`compare.md`、`passport.md` 是自評的表單，`month.md` 是第③圈的需求，都不在檢查範圍。
課程準備、學員不用改也不用看懂的：`argv.py`（第①圈印出 sys.argv）、`tests/test_cli.py`、`tests/test_month.py`（用 subprocess 真的打一次指令的測試；pytest 的 `tmp_path` 是 2-3 教過的）、`ai_summary.md`（範例示意：課程請 AI 摘要文件交回來的原樣）、`entries.csv`（範例帳）。
`probe/` 是 check 用的小程式（學員不用看；用 subprocess 跑學員的 ledger.py，用了 tempfile，不在學員的範圍）。
