# 2-12 第一部分（卷 B）　替 seats.py 的 seats_left 手寫兩個測試（3 題）
# 全程關掉 AI。seats_left 已經寫好了（是對的版本），它要做什麼，寫在 seats.py 的 docstring。
# 在這裡寫兩個 pytest 測試，一個測「剛好坐滿」，一個測「位子不夠坐」。名字用 test_ 開頭，期望值自己手算。
# 寫好在帳本資料夾打 uv run pytest lessons/2-12B/test_seats.py 跑跑看（要全部通過）。
# 交卷時，check 拿你的測試去跑對的版本，和 2 個寫錯的版本：
#   對的版本上全部通過，算 1 題；每抓到一個寫錯的版本，再算 1 題。
import pytest

from seats import seats_left


# 從這裡開始寫
