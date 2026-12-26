# 矯正包練習：期望值照需求自己手算；程式照需求做對了，是期望值算錯，就改測試（2-5 第③圈 先手算合計）
# 下面的 month_left 是對的版本。三個測試有一個期望值算錯了。
# 先用紙筆把三個都算一次，再打 uv run lessons/2-12/practice/p_handcalc.py；改那個算錯的數字（不要改 month_left），跑到三個都過。
import pytest


def month_left(budget, amounts):
    """這個月的預算還剩多少。退款記成負數，等於把錢加回來。"""
    return budget - sum(amounts)


def test_normal():
    assert month_left(1000, [300, 200]) == 500


def test_refund():
    assert month_left(1000, [600, -150]) == 250


def test_over():
    assert month_left(500, [400, 300]) == -200


if __name__ == "__main__":
    pytest.main([__file__])
