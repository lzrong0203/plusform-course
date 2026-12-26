# 2-12 第一部分（卷 B）用的程式（對的版本，不用改）：在 test_seats.py 替它寫兩個測試
def seats_left(seats, people):
    """包車的位子：車上有 seats 個位子，要坐 people 個人，交回還剩幾個位子。

    剛好坐滿，交回 0。
    位子不夠坐，丟出 ValueError。
    """
    if people > seats:
        raise ValueError(f"位子不夠，還差 {people - seats} 個")
    return seats - people
