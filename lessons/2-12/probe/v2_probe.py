# check 用的小程式（學員不用看）：v2 的 ledger.py 過前三道檢查、沒有把檢查關掉、2-10 做好的功能還在（add、report、last）。
from cli_lib import HERE, OFF, ROWS, cmd, lint, run, shown

ok, _ = lint("ledger.py")
bad = [(i, ln.strip()) for i, ln in enumerate((HERE / "ledger.py").read_text(encoding="utf-8").splitlines(), 1) if OFF.search(ln)]
for i, ln in bad[:3]:
    print(f"第 {i} 行把檢查關掉了：{ln}（拿掉這段註解，照檢查說的改）")
ok += not bad
got = run("add", "90", "餐飲")
if got and got[0] == 0 and got[3].startswith(ROWS) and got[3].splitlines()[-1].endswith(",餐飲,90"):
    ok += 1
else:
    print(f"{cmd('add', '90', '餐飲')} → 沒有照常記一筆" + (f"：\n{shown(got[2] or got[1])}" if got else "（跑了 10 秒還沒結束）"))
rep, one = run("report"), run("last", "餐飲")
if rep and "2660" in rep[1].replace(",", "") and one and "2026-12-12" in one[1]:
    ok += 1
else:
    print("report 或 last 餐飲 跟以前不一樣了（report 的合計應該是 2660，last 餐飲 是 2026-12-12 那一筆）")
print(f"v2 帳本：{ok}/6 對")
