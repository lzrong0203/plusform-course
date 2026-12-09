def trip_left(fund, costs):
    """旅遊基金扣掉每一筆花費，還剩多少。（壞版本：基金是負的沒有丟錯）"""
    total = 0
    for c in costs:
        total += c
    return fund - total
