# 2-8 用到的概念

這課的示範、起點檔、正確版（`reference/`）、壞版本、參考答案，只能用到下面這些概念。
老師端的 `tools/validate_lesson.py` 會用 Python 的 ast 模組粗略檢查；比 2-8 晚才教的概念，一定要標成「例外」並寫理由，validate 會把例外列出來。

## 可以用的概念

- 註解
- print
- 變數
- 資料型別（`None`、`isinstance`）
- 數字運算（`//`、`%`、`sum`、`min`、`max`）
- 字串操作（f-string）
- 函式呼叫
- 比較與邏輯（`!=`、`in`、`all`、assert）
- if
- while（settle 一直配對到每個人都是 0）
- for
- list（`[::-1]`：壞版本 m2 把分好的金額倒過來）
- tuple 與 set（一筆轉帳是 `(誰付, 付給誰, 金額)`）
- dict（`nets.get(name, 0)`、`dict(nets)` 複製一份）
- 推導式與 zip（`{name: net for … if net != 0}`、`zip(people, split(...))`、`all(v == 0 for v in …)`）
- 函式定義（ai_settle.py 在 settle 裡面再定義一個 search，用 `nonlocal` 改外面的 best）
- 預設值與關鍵字參數（`max(rest, key=rest.get)`）
- 型別提示與 lambda（`all(...)`、`key=rest.get` 把一個函式交出去）
- 模組與 import（`from split import split`、`from settle import balances, settle`）
- 例外處理（`raise ValueError(...)`）
- class（`nets.items()`、`rest.get`、`transfers.append` 這種物件和它的方法：1-24 教過）

`*.txt` 是對答，`需求單.md`、`interview.md`、`decision.md`、`checklist.md` 是 Markdown 的需求單和自評的表單，都不在檢查範圍。
課程準備、學員不用改也不用看懂的：`split.py`（2-3 的分帳）、`conftest.py`（讓 pytest 找得到同一個資料夾的檔）、`try_counter.py`（第③圈印出一組淨額要轉幾筆）、`ai_settle.py`、`ai_settle2.py`（範例示意：課程用同一份需求單交給 AI 拿回來的兩個版本，原樣放進來）。
`probe/` 是 check 用的小程式（學員不用看；保留題用了 threading 等 3 秒，不在學員的範圍）。
