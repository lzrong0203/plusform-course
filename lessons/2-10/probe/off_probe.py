# check 用的小程式（學員不用看）：第③圈 ledger.py 裡不能有把檢查關掉的註解（# noqa、# ruff: noqa、# type: ignore、# mypy: ignore-errors、# pyright: ignore）。
from cli_lib import HERE, OFF

bad = [(i, ln.strip()) for i, ln in enumerate((HERE / "ledger.py").read_text(encoding="utf-8").splitlines(), 1) if OFF.search(ln)]
for i, ln in bad[:3]:
    print(f"ledger.py 第 {i} 行把檢查關掉了：{ln}")
print("沒有關掉檢查：" + ("對" if not bad else "還沒對（拿掉這段註解，照檢查說的改程式）"))
