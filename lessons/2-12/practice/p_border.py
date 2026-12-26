# 矯正包練習：邊界（剛好）和不合法，都要各寫一個測試（2-3 第②圈 漏了哪些邊界情況）
# 第一步：照 test_normal 的樣子，再寫兩個測試：剛好 10 站（要交回 0）、超過 10 站（要丟出 ValueError，用 pytest.raises）。
#   打 uv run lessons/2-12/practice/p_border.py，三個都要過。
# 第二步：把 TARGET = stops_left 換成 bad_border 再跑、換成 bad_no_raise 再跑，各要有一個變紅。抓到了再換回來。
import pytest


def stops_left(done):
    """一張票可以坐 10 站，已經坐了 done 站，還能坐幾站。剛好 10 站交回 0；超過丟出 ValueError。"""
    if done > 10:
        raise ValueError(f"坐過頭了：{done} 站")
    return 10 - done


def bad_border(done):
    if done >= 10:
        raise ValueError(f"坐過頭了：{done} 站")
    return 10 - done


def bad_no_raise(done):
    return 10 - done


TARGET = stops_left


def test_normal():
    assert TARGET(3) == 7


# 第一步：在這裡再寫兩個測試


if __name__ == "__main__":
    pytest.main([__file__])
