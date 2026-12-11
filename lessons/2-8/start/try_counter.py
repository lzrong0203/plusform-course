# 第③圈：用你的 settle.py 算這組淨額要轉幾筆（課程準備的，不用改）
# 在帳本資料夾打：uv run lessons/2-8/try_counter.py
from settle import settle

nets = {"熊": 500, "兔": 400, "貓": -400, "狗": -300, "鴨": -200}
transfers = settle(nets)
for payer, payee, amount in transfers:
    print(f"{payer} 付給 {payee} {amount} 元")
print(f"共 {len(transfers)} 筆")
