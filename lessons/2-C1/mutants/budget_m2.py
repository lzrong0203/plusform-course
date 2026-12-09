def left_after(budget, spent):
    """這個月的預算，扣掉花掉的錢，還剩多少。（壞版本：花超過預算交回 0）"""
    if budget < 0:
        raise ValueError(f"預算不能是負的：{budget}")
    total = 0
    for x in spent:
        total += x
    left = budget - total
    if left < 0:
        return 0
    return left
