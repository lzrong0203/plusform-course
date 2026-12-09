# 矯正包練習：測試照需求寫，紅了是程式還沒做到，要改程式，不是把測試改成程式現在的樣子（2-3 第①圈 先紅後綠）
# 下面兩個測試照 docstring 寫，是對的。打 uv run lessons/2-C1/practice/p_redgreen.py，看哪一個紅了。
# 只改 free_shipping 那一行（不要動測試），跑到兩個都過。
import pytest


def free_shipping(total):
    """買滿 800 元（含 800 元）免運費，交回 True；不滿交回 False。"""
    return total > 800


def test_799():
    assert free_shipping(799) is False


def test_exactly_800():
    assert free_shipping(800) is True


if __name__ == "__main__":
    pytest.main([__file__])
