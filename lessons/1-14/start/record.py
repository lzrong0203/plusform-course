record = ("11/03", "午餐", 120)



# 1-14 第①圈：一筆帳（tuple）拆成三個名字。跟影片裡熊的 record.py 一樣：第 1 行寫好了，第 2、3 行空著。
# record 是一筆帳：日期、項目、金額，用圓括號包起來（tuple）。在上面空著的第 2、3 行寫：
#   第 2 行：用一行拆包，把 record 拆成 date、item、amount 三個名字
#   第 3 行：印出「11/03 午餐 120 元」：print 裡放 date、item、amount，最後是 "元"
# 寫好存檔，在帳本的終端機打：uv run lessons/1-14/record.py
# check 會把 record 換成別的一筆再跑一次，所以要用拆包拿，不要把答案直接寫進 print。
