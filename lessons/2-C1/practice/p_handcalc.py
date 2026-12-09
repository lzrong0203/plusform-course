# 矯正包練習：期望值自己手算；對的版本上沒過，是期望值算錯了（2-5 第③圈 先手算合計）
# 下面的 bill_total 是對的版本（check 用的那種）。三個測試有一個期望值算錯了。
# 先用紙筆把三個都算一次，再打 uv run lessons/2-C1/practice/p_handcalc.py；
# 改那個算錯的數字（不要改 bill_total），跑到三個都過。
import pytest


def bill_total(prices, people):
    """一桌的帳：全部加起來，再加一成服務費（整數，零頭不管），交回每個人付多少（零頭不管）。"""
    total = 0
    for p in prices:
        total += p
    total += total // 10
    return total // people


def test_two():
    assert bill_total([300, 500], 2) == 440


def test_one():
    assert bill_total([150], 1) == 165


def test_three():
    assert bill_total([200, 250, 150], 3) == 200


if __name__ == "__main__":
    pytest.main([__file__])
