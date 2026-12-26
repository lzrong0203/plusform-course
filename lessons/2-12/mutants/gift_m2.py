# 2-12（卷 A）壞版本 m2：餘額不夠沒有丟出 ValueError，交回負數
def card_left(balance, price):
    """用禮物卡買東西：卡裡有 balance 元，東西 price 元，交回卡裡還剩多少。

    剛好用完，交回 0。
    餘額不夠付，丟出 ValueError。
    """
    return balance - price
