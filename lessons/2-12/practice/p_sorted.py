# 矯正包練習：sorted 沒寫 reverse，小的在前；大的在最後一個（1-20、2-11 第②圈 一行版怎麼讀）
# 先不要跑。在紙上寫下四個 print 各印出什麼，再打 uv run lessons/2-12/practice/p_sorted.py 對答案。
rides = [("公車", 15), ("計程車", 320), ("捷運", 30)]

small_first = sorted(rides, key=lambda r: r[1])
print(small_first[0])
print(small_first[-1])

big_first = sorted(rides, key=lambda r: r[1], reverse=True)
print(big_first[0])
print(big_first[-1][0])
