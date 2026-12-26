# 矯正包練習：pytest.raises 下面那一行沒有丟出錯，報告寫 DID NOT RAISE（2-3 第②圈）
# 第一步：先不要改，打 uv run lessons/2-12/practice/p_raises.py，找到 DID NOT RAISE 那一行。
# 第二步：想想是測試寫錯、還是 pay 寫錯（看 docstring），改好再跑，兩個都要過。
import pytest


def pay(wallet, price):
    """付錢，交回錢包剩多少。錢不夠，丟出 ValueError。"""
    if price > wallet:
        return 0
    return wallet - price


def test_enough():
    assert pay(200, 50) == 150


def test_not_enough():
    with pytest.raises(ValueError):
        pay(100, 150)


if __name__ == "__main__":
    pytest.main([__file__])
