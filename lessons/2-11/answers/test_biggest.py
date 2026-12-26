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


def test_two_digits() -> None:
    a = row("2026-12-05", "餐飲", "85")
    b = row("2026-12-12", "餐飲", "180")
    assert biggest([a, b], 12) == {"餐飲": b}


def test_same_amount() -> None:
    a = row("2026-12-03", "交通", "500")
    b = row("2026-12-17", "交通", "500")
    assert biggest([a, b], 12) == {"交通": a}
