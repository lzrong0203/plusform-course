def left_after(budget, spent):
    """這個月的預算，扣掉花掉的錢，還剩多少。（壞版本：預算是負的沒有丟錯）"""
    total = 0
    for x in spent:
        total += x
    return budget - total
