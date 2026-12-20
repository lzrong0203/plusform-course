# check 用的小程式（學員不用看）：第③圈 report --month。
from cli_lib import report_case, usage_error

ok = 0
ok += report_case(("report", "--month", "11"), ["餐飲 455", "交通 500", "娛樂 320", "合計 1275"], unwant=["合計 2660"])
ok += report_case(("report",), ["合計 2660"])
ok += usage_error(("report", "--month", "13"), must=("--month",))
ok += usage_error(("report", "--month", "abc"), must=("--month",))
print(f"--month：{ok}/4 對")
