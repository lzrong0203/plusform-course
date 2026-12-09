def left_after(budget, spent):
    """這個月的預算，扣掉花掉的錢，還剩多少。

    budget：這個月的預算（整數）。
    spent：這個月每一筆花費（整數的 list）；退款記成負數，算進去會讓剩的變多。
    交回 budget 減掉全部花費的合計。花超過預算，交回負數（例如超支 50 元，交回 -50）。
    budget 是負的，丟出 ValueError。
    """
    if budget < 0:
        raise ValueError(f"預算不能是負的：{budget}")
    total = 0
    for x in spent:
        total += x
    return budget - total


if __name__ == "__main__":
    print(left_after(1000, [120, 80]))
