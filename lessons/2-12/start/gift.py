# 2-12 第一部分（卷 A）用的程式（對的版本，不用改）：在 test_gift.py 替它寫兩個測試
def card_left(balance, price):
    """用禮物卡買東西：卡裡有 balance 元，東西 price 元，交回卡裡還剩多少。

    剛好用完，交回 0。
    餘額不夠付，丟出 ValueError。
    """
    if price > balance:
        raise ValueError(f"餘額不夠，還差 {price - balance} 元")
    return balance - price
