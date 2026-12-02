# 三天兩夜旅行：算出總花費、每人要付多少
# 1. 天數，和每天吃飯、門票的花費
day_count = 3
day1 = 1280
day2 = 960
day3 = 450
# 2. 交通和住宿
train = 1500
hotel = 3200
# 3. 總花費
total = day1 + day2 + day3 + train + hotel
print(f"總花費 {total} 元")
# 4. 四個人平分
people = 4
each = total // people
rest = total % people
print(f"每人 {each} 元，零頭 {rest} 元")
# 5. 每人每天大約多少
per_day = each // days
print(f"每人每天大約 {per_day} 元")
