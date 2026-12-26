# check 用（學員不用看）：biggest(rows, month) 的六筆小帳，都是課程自己算好的答案。
import io
import sys
from contextlib import redirect_stdout

REAL = sys.stdout   # 學員的程式印的字收起來；結果一律印到 REAL
with redirect_stdout(io.StringIO()):
    from biggest import biggest


def row(day, category, amount):
    return {"日期": day, "分類": category, "金額": amount}


A = row("2026-12-03", "交通", "500")
B = row("2026-12-05", "餐飲", "85")
C = row("2026-12-12", "餐飲", "180")
D = row("2026-12-17", "交通", "500")
N = row("2026-11-15", "餐飲", "9000")
X = row("2026-12-20", "娛樂", "1200")
Y = row("2026-12-21", "娛樂", "320")
CASES = [
    ("每個分類各留最大的一筆", [A, C, Y], 12, {"交通": A, "餐飲": C, "娛樂": Y}),
    ("一筆 85、一筆 180：要留 180", [B, C], 12, {"餐飲": C}),
    ("一筆 1200、一筆 320：要留 1200", [X, Y], 12, {"娛樂": X}),
    ("別的月份不算", [N, B], 12, {"餐飲": B}),
    ("兩筆都是 500：留先記的那一筆", [A, D], 12, {"交通": A}),
    ("這個月一筆都沒有：交回空的 {}", [N], 12, {}),
]


def short(got):
    if not isinstance(got, dict):
        return repr(got)[:60]
    return "{" + "、".join(f"{k}: {v.get('日期')} {v.get('金額')} 元" if isinstance(v, dict) else f"{k}: {v!r}"[:40] for k, v in got.items()) + "}"


ok = 0
for title, rows, month, want in CASES:
    try:
        with redirect_stdout(io.StringIO()):
            got = biggest([dict(r) for r in rows], month)
    except Exception as e:  # 學員的程式什麼錯都可能有：印出來給他看，接著看下一筆
        print(f"{title} → 當掉了：{type(e).__name__}: {e}", file=REAL)
        continue
    if got == want:
        ok += 1
        print(f"{title} → 對", file=REAL)
    else:
        print(f"{title} → 應該是 {short(want)}，你的交回 {short(got)}", file=REAL)
print(f"biggest：{ok}/{len(CASES)} 筆對", file=REAL)
