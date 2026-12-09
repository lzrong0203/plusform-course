def left_after(budget, spent):
    """這個月的預算，扣掉花掉的錢，還剩多少。（壞版本：退款沒算進去）"""
    if budget < 0:
        raise ValueError(f"預算不能是負的：{budget}")
    total = 0
    for x in spent:
        if x > 0:
            total += x
    return budget - total
