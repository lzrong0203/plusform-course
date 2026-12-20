# check 用的小程式（學員不用看）：第②圈 什麼子指令都沒打，要被擋下來（印出 usage、結束代碼不是 0），三個子指令照常能用。
from cli_lib import report_case, usage_error

ok = usage_error(())
ok = ok and report_case(("report",), ["合計 2660"])
print("沒給子指令：" + ("對" if ok else "還沒對"))
