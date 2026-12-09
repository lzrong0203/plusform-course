# 矯正包練習：pytest.raises 寫在 with 後面，下面那一行要丟出錯；沒丟出來，報告寫 DID NOT RAISE（2-3 第②圈）
# 第一步：先不要改，打 uv run lessons/2-C1/practice/p_raises.py，找到 DID NOT RAISE 那一行。
# 第二步：在 test_zero_people 下面，照 test_negative 的樣子，再寫一個測試：人數是 0，也要丟出 ValueError。
# 第三步：改 per_person（不是改測試）：people 小於 1，就 raise ValueError，跑到全部都過。
import pytest


def per_person(total, people):
    """每個人付多少（整數，零頭不管）。people 小於 1，丟出 ValueError。"""
    return total // people if people else 0


def test_three_people():
    assert per_person(300, 3) == 100


def test_negative():
    with pytest.raises(ValueError):
        per_person(300, -1)


# def test_zero_people():（第二步寫在這裡）


if __name__ == "__main__":
    pytest.main([__file__])
