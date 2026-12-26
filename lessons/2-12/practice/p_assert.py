# 矯正包練習：assert 沒過，左邊是程式實際交回的，右邊是你寫的期望值（2-3 第①圈 先紅後綠）
# 先不要跑。在紙上寫下：報告裡 assert 後面的兩個數字各是多少？哪一個是 ride_total 算出來的？
# 寫好在帳本資料夾打 uv run lessons/2-12/practice/p_assert.py 對答案；再改 ride_total 那一行，跑到通過。
import pytest


def ride_total(rides):
    """這個月搭車一共多少元。"""
    total = 0
    for name, amount in rides:
        total = amount
    return total


def test_two_rides():
    assert ride_total([("公車", 15), ("捷運", 30)]) == 45


if __name__ == "__main__":
    pytest.main([__file__])
