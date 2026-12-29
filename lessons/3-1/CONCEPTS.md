# 3-1 用到的概念

這課的起點檔、正確版（`reference/`）、參考答案，只能用到下面這些概念（第 1、2 級教過的）。學員這課不寫 Python，主角是 git 指令。
老師端的 `tools/validate_lesson.py` 會用 Python 的 ast 模組粗略檢查；比 3-1 晚才教的概念，一定要標成「例外」並寫理由，validate 會把例外列出來。

## 可以用的概念

- 註解
- print
- 變數
- 資料型別（`None`）
- 數字運算（`len`）
- 字串操作（f-string、切片 `row["日期"][:7]`、`split`、`startswith`、`join`）
- input（v2 的 `ask`：1-2 教過）
- 函式呼叫
- 比較與邏輯（assert、`and`、`or`、`in`、`is None`）
- if
- for
- list（`append`、切片、`sorted`）
- tuple 與 set
- dict（`totals.get(category, 0)`、`os.environ.get`）
- 推導式與 zip
- 函式定義（docstring、return）
- 預設值與關鍵字參數（`encoding="utf-8-sig"`、`reverse=True`、`check=False`）
- 型別提示與 lambda
- 模組與 import（`subprocess`、`shutil`、`tempfile`、`pathlib`）
- 例外處理（`try`／`except`）
- 檔案讀寫（`with open(...)`、`Path(__file__).parent`、`exists()`）
- class（`Path`、`subprocess.run` 交回來的物件和它的方法：1-24 教過）
- CSV 與 JSON（`csv.DictReader`、`csv.writer`：2-4 教過）
- 環境變數（`os.environ`：2-7 教過）
- 命令列參數（argparse：2-9 教過）

指令（影片與 README 會打的）：`git log`、`git diff`、`git init`、`git status`、`git add`、`git commit`、`git restore`、`uv init --bare`、`uv add --dev`、`uv run`、`cp`、`cd`。

`find.txt`、`stage.txt`、`notes.txt` 是對答，`message.md` 是自評，都不在檢查範圍。
課程準備、學員不用看懂的：`look.py`、`look_tests.py`（只讀 my-ledger）、`make_bear.py` 和 `bear_history.txt`（做出熊的紀錄，`bear_history.txt` 是 git fast-export 的格式）、`first_add.txt`（要貼到 my-ledger 的測試）、`v2/`（2-12 的正確版，沒做完 2-12 的人從這裡接）。
