# 2-12（卷 A）老師的標準測試：docstring 的兩條規則各一個
import pytest

from gift import card_left


def test_exactly_used_up():
    assert card_left(500, 500) == 0


def test_not_enough():
    with pytest.raises(ValueError):
        card_left(500, 501)
