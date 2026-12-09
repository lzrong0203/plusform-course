# 矯正包練習：程式先出錯，assert 根本沒比到；最後一行是錯誤的種類，「檔名:數字」是第幾行（2-3 第②圈、2-4 千分位）
# 下面的 average 遇到空的 list 會出錯。先不要跑，在紙上寫下：
#   第一，test_empty 的報告最後一個 E 開頭的那一行，是什麼錯？第二，「p_crash.py:數字」的數字是幾？
# 寫好在帳本資料夾打 uv run lessons/2-C1/practice/p_crash.py 對答案；
# 再照 docstring 改好 average（空的交回 0），跑到兩個測試都過。
import pytest


def average(amounts):
    """一串金額的平均（整數）；空的 list 交回 0。"""
    total = 0
    for a in amounts:
        total += a
    return total // len(amounts)


def test_three():
    assert average([120, 15, 180]) == 105


def test_empty():
    assert average([]) == 0


if __name__ == "__main__":
    pytest.main([__file__])
