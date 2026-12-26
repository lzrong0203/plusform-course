# 2-12（卷 B）對的版本（跟 start/seats.py 同一份）
def seats_left(seats, people):
    """包車的位子：車上有 seats 個位子，要坐 people 個人，交回還剩幾個位子。

    剛好坐滿，交回 0。
    位子不夠坐，丟出 ValueError。
    """
    if people > seats:
        raise ValueError(f"位子不夠，還差 {people - seats} 個")
    return seats - people
