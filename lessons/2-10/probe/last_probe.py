# check 用的小程式（學員不用看）：第③圈 last 餐飲 印出餐飲最後一筆；last 咖啡（沒有這個分類）不能當掉。
from cli_lib import cmd, run, shown

ok = 0
got = run("last", "餐飲")
if got is None:
    print(f"{cmd('last', '餐飲')} → 跑了 10 秒還沒結束")
else:
    code, out, err, _ = got
    lines = [ln.strip() for ln in out.splitlines() if ln.strip()]
    if code == 0 and lines == ["2026-12-12 餐飲 180"]:
        print(f"{cmd('last', '餐飲')} → 對")
        ok += 1
    elif "invalid choice" in err:
        print(f"{cmd('last', '餐飲')} → ledger.py 還沒有 last 這個子指令：\n{shown(err, 2)}")
    else:
        print(f"{cmd('last', '餐飲')} → 應該只印一行「2026-12-12 餐飲 180」，你的印出：\n{shown(out + err)}")
got = run("last", "咖啡")
if got is None:
    print(f"{cmd('last', '咖啡')} → 跑了 10 秒還沒結束")
else:
    code, out, err, _ = got
    if "invalid choice" in err:
        print(f"{cmd('last', '咖啡')} → ledger.py 還沒有 last 這個子指令")
    elif "Traceback" in err or code != 0:
        print(f"{cmd('last', '咖啡')}（帳本裡沒有咖啡）→ 當掉了：\n{shown(err, 3)}")
    else:
        print(f"{cmd('last', '咖啡')}（帳本裡沒有咖啡）→ 對，沒有當掉")
        ok += 1
print(f"last：{ok}/2 對")
