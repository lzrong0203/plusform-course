# check 用的小程式（學員不用看）：第①圈 ask 打 120 照常記帳；打「一百」帳本不能被寫壞（當掉或印一句提醒都可以）。
from cli_lib import ROWS, cmd, run, shown

ok = 0
got = run("ask", stdin="120\n餐飲\n")
if got is None:
    print(f"{cmd('ask')}（金額 120、分類 餐飲）→ 跑了 10 秒還沒結束")
else:
    code, out, err, data = got
    lines = data.splitlines()
    if code == 0 and len(lines) == len(ROWS.splitlines()) + 1 and lines[-1].endswith(",餐飲,120"):
        print(f"{cmd('ask')}（金額 120、分類 餐飲）→ 對，記了一筆")
        ok += 1
    else:
        print(f"{cmd('ask')}（金額 120、分類 餐飲）→ 沒有照常記一筆：\n{shown(err or out)}")
got = run("ask", stdin="一百\n餐飲\n")
if got is None:
    print(f"{cmd('ask')}（金額 一百）→ 跑了 10 秒還沒結束（是不是一直重問？check 只給一次答案）")
else:
    code, out, err, data = got
    if data == ROWS:
        print(f"{cmd('ask')}（金額 一百）→ 對，帳本沒有被寫壞")
        ok += 1
    else:
        print(f"{cmd('ask')}（金額 一百）→ 帳本多了一行「{data.splitlines()[-1]}」：金額要先轉成 int 再交給 add")
print(f"ask：{ok}/2 對")
