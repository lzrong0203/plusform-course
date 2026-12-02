total = 0
text = input("金額，打 q 結束：")
while text != "q":
    total = total + int(text)
    print("目前合計", total, "元")
print("一共", total, "元")

# 果凍兔的版本（影片第①圈第三步）：迴圈裡少了「再問一次」，打 120 會一直印、停不下來。
# 跟著影片跑一次：uv run lessons/1-10/rabbit.py，打 120、按 Enter；
# 停不下來就在終端機按 Control C（Windows 的 Git Bash 一樣按 Ctrl+C）。這支不用交，check 不會看它。
