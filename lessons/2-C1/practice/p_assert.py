# 矯正包練習：assert 沒過時，左邊是程式算出來的，右邊是你寫的期望值（2-3 第①圈 先紅後綠）
# 下面的 with_tax 寫錯了。先不要跑，在紙上寫下：pytest 的報告裡，assert 那一行會寫成什麼？where 那一行呢？
# 寫好在帳本資料夾打 uv run lessons/2-C1/practice/p_assert.py 對答案。
import pytest


def with_tax(price):
    """加上 5% 的稅（整數）。"""
    return price + price // 10


def test_with_tax():
    assert with_tax(200) == 210


if __name__ == "__main__":
    pytest.main([__file__])
