# 檢核站 5　第二部分：替 budget.py 的 left_after 寫測試（4 題）
# 全程關掉 AI。left_after 已經寫好了（是對的版本），它要做什麼，寫在 budget.py 的 docstring。
# 在這個檔案寫 pytest 測試：函式名字用 test_ 開頭，期望值自己手算。docstring 寫的每一件事，都要有測試。
# 交卷時，check 拿你的測試去跑對的版本，和 3 個寫錯的版本（壞版本）：
#   對的版本上全部通過，算 1 題；每抓到一個壞版本，再算 1 題。
# 寫好在帳本資料夾打 uv run pytest lessons/2-C1 跑跑看（要全部通過）。
import pytest

from budget import left_after


# 從這裡開始寫
