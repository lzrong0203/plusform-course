# check 用的小程式（學員不用看）：保留題，7 份學員沒看過的帳。每一份放一個新的資料夾、真的打一次 export，再看存出來的檔；不動學員的帳。
# 每一份只看一件事，一件事沒做到不會連累別份（欄名、順序那一份才看格式）。
import csv
import io
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
HEAD = "日期,分類,金額\n"


def export(body, month):
    """回傳（結束代碼, 印出來的, 錯誤訊息, 存出來的檔的位元組或 None, 跑完帳本有沒有變）。"""
    d = Path(tempfile.mkdtemp(dir=HERE))
    shutil.copyfile(HERE / "ledger.py", d / "ledger.py")
    raw = (HEAD + body).encode("utf-8")
    (d / "entries.csv").write_bytes(raw)
    env = dict(os.environ, PYTHONIOENCODING="utf-8")
    p = subprocess.run([sys.executable, "-B", str(d / "ledger.py"), "export", month], cwd=d, stdin=subprocess.DEVNULL, capture_output=True, text=True,
                       encoding="utf-8", errors="replace", env=env, timeout=10)
    out = d / f"report-{month}.csv"
    return p.returncode, p.stdout, p.stderr, out.read_bytes() if out.exists() else None, (d / "entries.csv").read_bytes() == raw


def table(data):
    """存出來的檔讀成 {第一欄: 第二欄的數字}（第一列是欄位名稱，不算）。"""
    rows = [r for r in csv.reader(io.StringIO(data.decode("utf-8-sig"))) if r]
    return rows, {r[0]: int(r[1]) for r in rows[1:]}


def year(got):
    _, t = table(got[3])
    want = {"餐飲": 200, "交通": 60, "總計": 260}
    return None if t == want else f"總計應該是 260，你的是 {t.get('總計', '沒有')}（別年的 11 月也算進去了嗎？）"


def refund(got):
    _, t = table(got[3])
    return None if t == {"娛樂": 300, "餐飲": 180, "總計": 480} else f"退款 -120 要扣掉，餐飲應該是 180，你的是 {t.get('餐飲', '沒有')}"


def comma(got):
    rows, t = table(got[3])
    return None if t.get("餐飲,外送") == 350 else f"分類「餐飲,外送」要在同一格，你的那一列是 {rows[1] if len(rows) > 1 else rows}"


def order(got):
    rows, _ = table(got[3])
    want = [["分類", "合計"], ["居家", "900"], ["餐飲", "500"], ["交通", "40"], ["總計", "1440"]]
    if rows == want:
        return None
    i = next((k for k in range(5) if k >= len(rows) or rows[k] != want[k]), 5)
    return f"第 {i + 1} 列應該是 {','.join(want[i]) if i < 5 else '（沒有了）'}，你的是 {','.join(rows[i]) if i < len(rows) else '（沒有）'}"


def empty(got):
    if got[3] is not None:
        return "這個月沒有帳，不要存檔，你存了一個"
    return None if "2026-09 沒有帳" in got[1] else "要印「2026-09 沒有帳」"


def bom(got):
    return None if got[3].startswith(b"\xef\xbb\xbf") else "檔案開頭沒有 BOM，Excel 點兩下打開，中文可能變亂碼（2-4 的 utf-8-sig）"


def same(got):
    return None if got[4] else "匯出以後，entries.csv 被改到了"


CASES = [
    ("去年、明年也有 11 月", "2025-11-08,餐飲,90\n2026-11-03,餐飲,200\n2026-11-20,交通,60\n2027-11-01,交通,500\n", "2026-11", year),
    ("有退款", "2026-08-02,餐飲,300\n2026-08-05,娛樂,300\n2026-08-06,餐飲,-120\n", "2026-08", refund),
    ("分類名字裡有逗號", '2026-07-01,"餐飲,外送",200\n2026-07-02,"餐飲,外送",150\n', "2026-07", comma),
    ("欄位、順序、總計", "2026-06-01,餐飲,120\n2026-06-03,居家,900\n2026-06-09,交通,40\n2026-06-30,餐飲,380\n", "2026-06", order),
    ("那個月沒有帳", "2026-08-02,餐飲,300\n", "2026-09", empty),
    ("用 Excel 點兩下打開", "2026-05-02,餐飲,300\n", "2026-05", bom),
    ("匯出以後的帳本", "2026-04-02,餐飲,300\n2026-04-03,交通,40\n", "2026-04", same),
]
good = 0
for i, (title, body, month, judge) in enumerate(CASES, 1):
    try:
        got = export(body, month)
        if "invalid choice" in got[2]:
            problem = "ledger.py 還沒有 export 這個子指令"
        elif got[0] != 0:
            problem = "當掉了：" + (got[2].strip().splitlines() or ["（沒有訊息）"])[-1]
        elif got[3] is None and judge not in (empty, same):
            problem = f"ledger.py 旁邊沒有 report-{month}.csv"
        else:
            problem = judge(got)
    except subprocess.TimeoutExpired:
        problem = "跑了 10 秒還沒結束"
    except Exception as exc:   # 存出來的檔讀不懂
        problem = f"存出來的檔讀不懂：{type(exc).__name__}: {exc}"
    good += problem is None
    print(f"第 {i} 份（{title}）→ {problem or '對'}")
print(f"保留題：{good}/{len(CASES)} 對")
