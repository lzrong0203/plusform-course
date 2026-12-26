# 矯正包練習：測試改鬆了，程式算錯也會過（2-3 第③圈 AI 寫的測試，你來審）
# 下面的 month_sum 是寫錯的版本（退款沒有扣）。先不要跑，在紙上寫下：三個測試，哪幾個會過？
# 打 uv run lessons/2-12/practice/p_loose.py 對答案；把過了的那兩個，改成自己手算的期望值（用 ==），改到三個都抓得到（都變紅）。
import pytest


def month_sum(amounts):
    return sum(a for a in amounts if a > 0)


def test_a():
    assert month_sum([500, -120]) > 0


def test_b():
    assert month_sum([500, -120]) is not None


def test_c():
    assert month_sum([500, -120]) == 380


if __name__ == "__main__":
    pytest.main([__file__])
