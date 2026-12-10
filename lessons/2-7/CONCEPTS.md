# 2-7 用到的概念

這課的示範、起點檔、正確版（`reference/`）、壞版本、參考答案，只能用到下面這些概念。
老師端的 `tools/validate_lesson.py` 會用 Python 的 ast 模組粗略檢查；比 2-7 晚才教的概念，一定要標成「例外」並寫理由，validate 會把例外列出來。

## 可以用的概念

- 註解
- print
- 變數
- 資料型別（`None`）
- 數字運算（`31.5` 這種有小數點的數字、`len(value) >= 2`）
- 字串操作（f-string、`startswith`、`partition`、`strip`）
- 函式呼叫
- 比較與邏輯（`not`、`in`、`!=`、assert）
- if
- while（`break`：key_scan.py 找到第一行就停）
- for
- list
- tuple 與 set
- dict（`params={...}`、`headers={...}`）
- 推導式與 zip（`any(... for ...)`、`sorted(... for ...)`）
- 函式定義（函式裡面再定義一個 handler：測試的假回應）
- 型別提示與 lambda（`any(...)`：key_scan.py、練習站）
- 預設值與關鍵字參數（`params=`、`headers=`、`timeout=`、`transport=`、`encoding=`、`match=`）
- 模組與 import（`from keyrate import fetch_rate`、`if __name__ == "__main__":`）
- 例外處理（try／except、`raise RuntimeError(...)`）
- 檔案讀寫（`open(..., "a")`、`with`、`Path`、`read_text`）
- class（`httpx.Client(...)`、`r.json()` 這種物件和它的方法：1-24 教過；練習站 rate_server.py 的 `class Handler`）
- CSV 與 JSON（`json.dumps`：練習站回的資料）
- 呼叫網路 API（httpx：`get`、`params`、`headers`、`timeout`、`raise_for_status`、`Client`、`MockTransport`、`Response`、`HTTPStatusError`）
- 環境變數（`os.getenv`、`os.environ`、python-dotenv 的 `load_dotenv`）

`*.txt` 是對答，`tutor.md`、`decision.md` 是自評的表單，都不在檢查範圍。
課程準備、學員不用改也不用看懂的：`rate_server.py`（本機的練習匯率站，只綁 127.0.0.1、匯率和金鑰都是假的）、`keyrate.py`（跟練習站要匯率的函式）、`conftest.py`（測試時關掉 load_dotenv、擋住真的連線）、`key_scan.py`（金鑰掃描，只讀、不改檔案）、`ai_daily.py`（範例示意：課程固定的一份 AI 寫的程式）。
`probe/` 是 check 用的小程式（學員不用看）。測試的 `monkeypatch.setenv`、`monkeypatch.delenv`、`pytest.raises`、`tmp_path` 是 2-3 教過的 pytest 寫法（`match=` 是錯誤訊息裡要找得到的字）。
