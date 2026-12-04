from money import to_yuan

while True:
    text = input("金額：")
    amount = to_yuan(text)
    print("記下", amount, "元")
    break


# 1-22 第①圈：記一筆帳（跟 money.py 放在同一個資料夾）。說明放在最下面，上面程式的行號才跟影片一樣。
# 現在打「一百」或「-35」，它會當掉（Traceback），或把負數記下來。
# 1. 先在 money.py 的 to_yuan 加上：金額是負數，就 raise ValueError，訊息裡放進那個值。
# 2. 再改上面的程式（跟影片一樣）：
#    第 5 行 amount = to_yuan(text) 往右縮四格，上面加一行 try:；
#    print 和 break 也往右縮四格，上面加一行 else:；
#    try 和 else 中間加 except ValueError as e:，下一行印出「請再輸入一次。」和 e，迴圈再問一次。
# 寫完在帳本資料夾打：uv run lessons/1-22/add.py，打一百、-35、120 試試看。
