entries = [("餐飲", 120), ("交通", 30),
           ("餐飲", 85), ("交通", 45), ("娛樂", 200)]
totals = {}
for kind, amount in entries:
    
print(totals)


# 熊的 subtotal.py（影片第①圈「換熊自己打一次」）：第 5 行空著（已經空好四格），可以跟著影片打一次：
# 第 5 行打 totals[kind] = totals.get(kind, 0) + amount，存檔後在帳本資料夾打 uv run lessons/1-15/subtotal.py。
# 這支不用交，check 不會看它。
