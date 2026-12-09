# 矯正包練習：docstring 寫的每一件事都要有測試——一般的、退款（負數）、花超過（結果是負的）、要丟錯的（2-3 第②圈、2-5 第③圈）
# 第一步：在下面寫四個測試（期望值自己手算），打 uv run lessons/2-C1/practice/p_edges.py，四個都要過。
# 第二步：把第 46 行的 TARGET = wallet_left 換成 TARGET = bad_refund 再跑，至少一個要變紅；
#   再換成 bad_over、bad_no_raise 各跑一次。三個都抓得到，就做完了（最後換回 wallet_left）。
import pytest


def wallet_left(money, spent):
    """錢包裡的錢扣掉花費，還剩多少。退款記成負數；花超過交回負數；money 是負的，丟出 ValueError。"""
    if money < 0:
        raise ValueError(f"錢不能是負的：{money}")
    total = 0
    for x in spent:
        total += x
    return money - total


def bad_refund(money, spent):
    if money < 0:
        raise ValueError(f"錢不能是負的：{money}")
    total = 0
    for x in spent:
        if x > 0:
            total += x
    return money - total


def bad_over(money, spent):
    if money < 0:
        raise ValueError(f"錢不能是負的：{money}")
    total = 0
    for x in spent:
        total += x
    if money - total < 0:
        return 0
    return money - total


def bad_no_raise(money, spent):
    total = 0
    for x in spent:
        total += x
    return money - total


TARGET = wallet_left


def test_normal():
    assert TARGET(500, [100, 50]) == 350


# 第一步：照 test_normal 的樣子，再寫退款、花超過、money 是負的（with pytest.raises）三個測試


if __name__ == "__main__":
    pytest.main([__file__])
