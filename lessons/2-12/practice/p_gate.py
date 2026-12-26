# 矯正包練習：一行驗收指令停在哪一道，照它說的改型別（2-10 第①圈 mypy --strict、第③圈 一行驗收指令）
# 這支練習會照 ruff check、ruff format --check、mypy --strict、pytest 的順序，檢查它自己；前一道沒過，後面的就不跑。
# 先不要跑。在紙上寫下：會停在哪一道？pytest 會跑嗎？
# 打 uv run lessons/2-12/practice/p_gate.py 對答案；再照 docstring 改 find_first 的型別，跑到四道都過。
import subprocess
import sys

STEPS = [
    ["ruff", "check"],
    ["ruff", "format", "--check"],
    ["mypy", "--strict"],
    ["pytest", "-q"],
]


def find_first(names: list[str], word: str) -> str:
    """第一個有 word 的名字；都沒有，交回 None。"""
    for name in names:
        if word in name:
            return name
    return None


def test_find_first() -> None:
    assert find_first(["早餐", "晚餐"], "晚") == "晚餐"


if __name__ == "__main__":
    for step in STEPS:
        r = subprocess.run([sys.executable, "-m", *step, __file__], check=False)
        if r.returncode != 0:
            print("停在", " ".join(step))
            break
    else:
        print("四道都過")
