# 矯正包練習：兩種假測試——不管程式怎麼寫錯都會過的、照程式的算法算期望值的（2-3 第③圈）
# 下面四個測試，每一個都拿對的版本（right）和寫錯的版本（bad）各跑一次。
# 先不要跑，在紙上圈出：哪兩個測試是假測試？四個測試在兩個版本上，各會過還是會紅？
# 寫好打 uv run lessons/2-C1/practice/p_fake.py 對答案（-v：每個測試的兩個版本各印一行）。
import pytest


def total_right(amounts):
    """把金額加起來（退款是負數，照樣加）。"""
    s = 0
    for a in amounts:
        s += a
    return s


def total_bad(amounts):
    """寫錯的版本：退款被跳過了。"""
    s = 0
    for a in amounts:
        if a > 0:
            s += a
    return s


AMOUNTS = [300, 120, -100]


@pytest.mark.parametrize("total", [total_right, total_bad], ids=["right", "bad"])
def test_hand(total):
    assert total(AMOUNTS) == 320


@pytest.mark.parametrize("total", [total_right, total_bad], ids=["right", "bad"])
def test_is_int(total):
    assert total(AMOUNTS) >= 0


@pytest.mark.parametrize("total", [total_right, total_bad], ids=["right", "bad"])
def test_copy(total):
    expected = 0
    for a in AMOUNTS:
        if a > 0:
            expected += a
    assert total(AMOUNTS) == expected


@pytest.mark.parametrize("total", [total_right, total_bad], ids=["right", "bad"])
def test_empty(total):
    assert total([]) == 0


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
