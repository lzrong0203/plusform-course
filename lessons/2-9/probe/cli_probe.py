# check 用的小程式（學員不用看）：第①圈 add、list、report 三個子指令，加上金額打成中文要被擋下來。
from cli_lib import ROWS, cmd, report_case, run, shown, usage_error

ok = 0
got = run("add", "120", "餐飲")
if got is None:
    print(f"{cmd('add', '120', '餐飲')} → 跑了 10 秒還沒結束")
else:
    code, out, err, data = got
    last = data.strip().splitlines()[-1]
    if code != 0 or "Traceback" in err:
        print(f"{cmd('add', '120', '餐飲')} → 出錯了：\n{shown(err)}")
    elif data == ROWS:
        print(f"{cmd('add', '120', '餐飲')} → entries.csv 沒有多一行（add 有呼叫 add(金額, 分類) 嗎？）")
    elif not last.endswith(",餐飲,120"):
        print(f"{cmd('add', '120', '餐飲')} → entries.csv 最後一行應該是「日期,餐飲,120」，你的是「{last}」")
    else:
        print(f"{cmd('add', '120', '餐飲')} → 對")
        ok += 1
ok += report_case(("list",), ["2026-11-15 餐飲 240", "2026-12-12 餐飲 180"])
ok += report_case(("report",), ["餐飲 840", "交通 1500", "娛樂 320", "合計 2660"])
ok += usage_error(("add", "一百", "餐飲"))
print(f"三個子指令：{ok}/4 對")
