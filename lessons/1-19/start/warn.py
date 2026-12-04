def warn(total, budget):
    if total > budget:
        return "超過預算"
    return "還在預算內"

print(warn(1200))


# 1-19 熊的示範檔（不算作業，check 不看）：行號跟影片裡熊的 warn.py 一樣，可以跟著影片打一次。
# 第 1 行 budget 後面打 =1000，第 7 行打 print(warn(1200, budget=1500))，存檔，再到帳本資料夾打 uv run lessons/1-19/warn.py
