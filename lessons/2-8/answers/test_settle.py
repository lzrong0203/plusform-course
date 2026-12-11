# 2-8 參考答案：熊的驗收（第①圈三筆範例＋第②圈訪談補的兩筆；第③圈把「最少」改成「不超過人數−1」）
from settle import balances, settle


def left(nets, transfers):
    """照轉帳清單轉完以後，每個人還差多少（全部是 0 才算結清）。"""
    rest = dict(nets)
    for payer, payee, amount in transfers:
        rest[payer] = rest[payer] + amount
        rest[payee] = rest[payee] - amount
    return rest


def check(bills, want):
    nets = balances(bills)
    assert nets == want
    t = settle(nets)
    assert all(v == 0 for v in left(nets, t).values())
    assert len(t) <= len(nets) - 1   # 不超過人數−1


def test_trip1():
    # 範例一：熊付 600，熊、兔分
    check([("熊", 600, ["熊", "兔"])], {"熊": 300, "兔": -300})


def test_trip2():
    # 範例二：熊付 900、兔付 300，三個人都分
    bills = [("熊", 900, ["熊", "兔", "貓"]), ("兔", 300, ["熊", "兔", "貓"])]
    check(bills, {"熊": 500, "兔": -100, "貓": -400})


def test_trip3():
    # 範例三：熊付 800、狗付 400，四個人都分
    bills = [("熊", 800, ["熊", "兔", "貓", "狗"]), ("狗", 400, ["熊", "兔", "貓", "狗"])]
    check(bills, {"熊": 500, "兔": -300, "貓": -300, "狗": 100})


def test_not_joined():
    # 第②圈：有人沒參加某一筆（貓沒吃第一餐）
    bills = [("熊", 600, ["熊", "兔"]), ("貓", 300, ["熊", "兔", "貓"])]
    check(bills, {"熊": 200, "兔": -400, "貓": 200})


def test_leftover():
    # 第②圈：零頭給誰（1000 三個人分，名單第一個人多 1 元）
    check([("貓", 1000, ["熊", "兔", "貓"])], {"熊": -334, "兔": -333, "貓": 667})
