def trip_left(fund, costs):
    """旅遊基金扣掉每一筆花費，還剩多少。（壞版本：超支交回正數）"""
    if fund < 0:
        raise ValueError(f"基金不能是負的：{fund}")
    total = 0
    for c in costs:
        total += c
    return abs(fund - total)
