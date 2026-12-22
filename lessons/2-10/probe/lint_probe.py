# check 用的小程式（學員不用看）：第①圈 ledger.py 過一行驗收指令的前三道（ruff check、ruff format --check、mypy --strict）。
from cli_lib import lint

ok, n = lint("ledger.py")
print(f"ledger.py 三道檢查：{ok}/{n} 過")
