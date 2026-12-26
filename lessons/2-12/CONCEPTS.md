# 2-12 用到的概念

這一關的考卷、起點檔、正確版（`reference/`）、壞版本（`mutants/`）、老師的標準測試、矯正包練習（`practice/`），只能用到下面這些概念（第 2 級 2-1～2-11 教過的，加上第 1 級）。卷 A、卷 B（`B/`）一樣。
老師端的 `tools/validate_lesson.py` 會用 Python 的 ast 模組粗略檢查；比 2-12 晚才教的概念，一定要標成「例外」並寫理由，validate 會把例外列出來。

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
課程準備、學員不用看懂的：`start_later/v2/tests/test_export.py` 的 `export_month`（用 subprocess 真的打一次 export，2-10 的測試也是這樣寫）、`start_later/v2/ledger_ai.py`（AI 照四段需求單交回來的原樣，用到 `Iterable`、`raise … from exc`、`with_name` 這些還沒教的寫法；沒開 GitHub 帳號的同學拿它來驗收，不用看懂每一行）、`card.csv`、`ride.csv`（課程編的假資料）。
`probe/` 是 check 用的小程式（學員不用看；用 subprocess 跑學員的程式、用帳本 .venv 的 ruff、mypy 檢查，用了 tempfile、re、io，不在學員的範圍）。
