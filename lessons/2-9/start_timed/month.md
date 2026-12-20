# 2-9 第③圈：計時題（只准查 docs.python.org）

## 需求
- `report` 加一個 `--month`：`uv run lessons/2-9/ledger.py report --month 11` 只算 11 月。
- 不加 `--month`，照舊算全部。
- 月份打錯（例如 `--month 13`）：要看到看得懂的錯誤訊息，不是一大段 Traceback。
- `report()` 已經會只算某一個月（`report(11)`），你要做的是讓命令列接得到 `--month`。

## 規矩
- 只准查 Python 官方文件（docs.python.org），不問 AI、不搜別的網站。
- 先對版本：在帳本打 `uv run python --version`，文件左上角選一樣的版本。
- 做完跑 `uv run pytest lessons/2-9`（test_month.py 三個測試要過）。
- 計時算到你最後一次存檔 ledger.py：只記錄、不扣分。
