# 2-12（卷 A）壞版本 m1：剛好用完也丟出 ValueError
def card_left(balance, price):
    """用禮物卡買東西：卡裡有 balance 元，東西 price 元，交回卡裡還剩多少。

    剛好用完，交回 0。
    餘額不夠付，丟出 ValueError。
    """
    if price >= balance:
        raise ValueError(f"餘額不夠，還差 {price - balance} 元")
    return balance - price
