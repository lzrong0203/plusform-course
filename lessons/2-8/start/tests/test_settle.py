# 2-8：多人分帳的驗收（照需求單的「怎樣算做完」寫；settle.py 交給 AI 寫）
# 一筆範例帳寫成一個 test_ 開頭的函式：帳、每個人的淨額、轉幾筆。
from settle import balances, settle


def left(nets, transfers):
    """照轉帳清單轉完以後，每個人還差多少（全部是 0 才算結清）。"""
    rest = dict(nets)
    for payer, payee, amount in transfers:
        rest[payer] = rest[payer] + amount
        rest[payee] = rest[payee] - amount
    return rest


def check(bills, want, count):
    nets = balances(bills)
    assert nets == want
    t = settle(nets)
    assert all(v == 0 for v in left(nets, t).values())
    assert len(t) == count   # 轉帳次數最少（自己手算的）


def test_trip1():
    # 範例一：熊付 600，熊、兔分
    check([("熊", 600, ["熊", "兔"])], {"熊": 300, "兔": -300}, 1)


# 換你寫：範例二、範例三（照需求單「怎樣算做完」寫的帳）
