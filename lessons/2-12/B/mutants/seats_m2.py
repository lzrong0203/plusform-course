# 2-12（卷 B）壞版本 m2：位子不夠沒有丟出 ValueError，交回負數
def seats_left(seats, people):
    """包車的位子：車上有 seats 個位子，要坐 people 個人，交回還剩幾個位子。

    剛好坐滿，交回 0。
    位子不夠坐，丟出 ValueError。
    """
    return seats - people
