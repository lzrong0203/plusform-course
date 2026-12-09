def trip_left(fund, costs):
    """旅遊基金扣掉每一筆花費，還剩多少。

    fund：旅遊基金（整數）。
    costs：每一筆花費（整數的 list）；有人退錢記成負數，算進去會讓剩的變多。
    交回 fund 減掉全部花費的合計。花超過基金，交回負數（例如超支 30 元，交回 -30）。
    fund 是負的，丟出 ValueError。
    """
    if fund < 0:
        raise ValueError(f"基金不能是負的：{fund}")
    total = 0
    for c in costs:
        total += c
    return fund - total


if __name__ == "__main__":
    print(trip_left(5000, [1200, 800]))
