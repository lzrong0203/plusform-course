# 2-12（卷 B）老師的標準測試：docstring 的兩條規則各一個
import pytest

from seats import seats_left


def test_exactly_full():
    assert seats_left(20, 20) == 0


def test_too_many():
    with pytest.raises(ValueError):
        seats_left(20, 21)
