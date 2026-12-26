# 課程準備：同一份測試，兩種寫法都要過。
import settle_max
import settle_order
from split import balances

EVERYONE = ["熊", "兔", "貓", "狗"]
TRIP = [("熊", 1200, EVERYONE), ("兔", 800, EVERYONE), ("貓", 400, EVERYONE)]


def check(nets: dict[str, int], transfers: list[tuple[str, str, int]]) -> None:
    left = dict(nets)
    for payer, payee, amount in transfers:
        assert amount > 0
        left[payer] += amount
        left[payee] -= amount
    assert all(net == 0 for net in left.values())  # 轉完每個人都是 0
    assert len(transfers) <= len(nets) - 1  # 不超過人數−1


def test_max() -> None:
    nets = balances(TRIP)
    check(nets, settle_max.settle(nets))


def test_order() -> None:
    nets = balances(TRIP)
    check(nets, settle_order.settle(nets))


def test_five_people() -> None:
    nets = {"熊": 500, "兔": 400, "貓": -400, "狗": -300, "鴨": -200}  # 2-8 那一組
    check(nets, settle_max.settle(nets))
    check(nets, settle_order.settle(nets))
