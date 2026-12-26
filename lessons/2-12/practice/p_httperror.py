# 矯正包練習：沒有回應是一種錯，狀態碼不對是另一種；httpx.HTTPError 兩種都算（2-6 第①圈 逾時、狀態碼）
# 先不要跑。在紙上寫下：第一次用 ONLY = httpx.HTTPStatusError 跑，兩行各印出什麼？
# 打 uv run lessons/2-12/practice/p_httperror.py 對答案；再把 ONLY 那一行改成 httpx.HTTPError，跑到兩行都是「接到了」。
# （還沒裝 httpx 的話，先在帳本資料夾打 uv add httpx）
import httpx

ONLY = httpx.HTTPStatusError

ERRORS = {
    "沒有回應": httpx.ConnectTimeout("timed out"),
    "狀態碼 429": httpx.HTTPStatusError("429", request=None, response=None),
}

for name, error in ERRORS.items():
    try:
        raise error
    except ONLY:
        print(name, "→ 接到了")
    except httpx.HTTPError:
        print(name, "→ 沒有接到")
