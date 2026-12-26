# 課程準備：同一趟旅行、同樣三筆帳，換一個順序記，兩種寫法的轉帳清單會不會變？
import settle_max
import settle_order
from split import balances

EVERYONE = ["熊", "兔", "貓", "狗"]
HOTEL = ("熊", 1200, EVERYONE)  # 熊付住宿
DINNER = ("兔", 800, EVERYONE)  # 兔付晚餐
TICKET = ("貓", 400, EVERYONE)  # 貓付門票


def show(title: str, transfers: list[tuple[str, str, int]]) -> None:
    print(title)
    for payer, payee, amount in transfers:
        print(f"  {payer} 付給 {payee} {amount} 元")


print("先記住宿")
nets = balances([HOTEL, DINNER, TICKET])
show(" 挑最大的", settle_max.settle(nets))
show(" 照順序", settle_order.settle(nets))
print("先記晚餐")
nets = balances([DINNER, HOTEL, TICKET])
show(" 挑最大的", settle_max.settle(nets))
show(" 照順序", settle_order.settle(nets))
