# 老師的標準測試（2-C1 第二部分，卷 A）：docstring 的每一句各一個測試，期望值手算
import pytest

from budget import left_after


def test_normal():
    assert left_after(1000, [120, 80]) == 800


def test_refund():
    assert left_after(1000, [300, -100]) == 800


def test_over_budget():
    assert left_after(100, [80, 70]) == -50


def test_zero_budget():
    assert left_after(0, []) == 0


def test_negative_budget():
    with pytest.raises(ValueError):
        left_after(-1, [10])
