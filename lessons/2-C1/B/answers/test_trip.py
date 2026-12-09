# 老師的標準測試（2-C1 第二部分，卷 B）：docstring 的每一句各一個測試，期望值手算
import pytest

from trip import trip_left


def test_normal():
    assert trip_left(5000, [1200, 800]) == 3000


def test_refund():
    assert trip_left(500, [400, -100]) == 200


def test_over():
    assert trip_left(100, [90, 40]) == -30


def test_zero_fund():
    assert trip_left(0, []) == 0


def test_negative_fund():
    with pytest.raises(ValueError):
        trip_left(-10, [])
