# 矯正包練習：pytest 報告裡，方括號是哪一組資料（2-3 第①圈 parametrize）
# 下面的 stamps 寫錯了一個地方，parametrize 有四組。先不要跑，在紙上寫下：
#   哪幾組會沒過？那幾個測試的名字，方括號裡會寫什麼？
# 寫好在帳本資料夾打 uv run lessons/2-C1/practice/p_param.py 對答案（-v：一組印一行）。
import pytest


def stamps(total):
    """每滿 200 元蓋 1 個章。"""
    return (total + 1) // 200


@pytest.mark.parametrize("total, expected", [
    (199, 0),
    (200, 1),
    (399, 1),
    (450, 2),
])
def test_stamps(total, expected):
    assert stamps(total) == expected


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
