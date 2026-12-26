# 每個分類最大的一筆：換一種寫法，用同一份測試（只改下面這一行 import）
from biggest import biggest


def row(day: str, category: str, amount: str) -> dict[str, str]:
    return {"日期": day, "分類": category, "金額": amount}


def test_each_category() -> None:
    a = row("2026-12-03", "交通", "500")
    b = row("2026-12-05", "餐飲", "240")
    c = row("2026-12-12", "餐飲", "180")
    assert biggest([a, b, c], 12) == {"交通": a, "餐飲": b}


def test_other_month() -> None:
    a = row("2026-11-28", "餐飲", "900")
    b = row("2026-12-12", "餐飲", "180")
    assert biggest([a, b], 12) == {"餐飲": b}


# 第①圈換你寫：test_two_digits（餐飲一筆 180、一筆 85，要留 180）
# 第②圈換你寫：test_same_amount（交通兩筆都是 500，要留先記的那一筆）
