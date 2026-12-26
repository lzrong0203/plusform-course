# check 用（學員不用看）：跑一次學員的 bench.py。要用 timeit、兩份 settle 都量到、印得出數字。快慢不管：每台電腦都不一樣。
import os
import re
import subprocess
import sys

LIMIT = 90
src = open("bench.py", encoding="utf-8").read()
code = "\n".join(line.split("#")[0] for line in src.splitlines())
missing = [w for w in ("timeit", "settle_max", "settle_order") if w not in code]
if missing:
    print("bench.py 裡還沒有用到：" + "、".join(missing))
    raise SystemExit
env = dict(os.environ, PYTHONIOENCODING="utf-8")
try:
    p = subprocess.run([sys.executable, "-B", "bench.py"], capture_output=True, text=True, encoding="utf-8", errors="replace", env=env, timeout=LIMIT)
except subprocess.TimeoutExpired:
    print(f"bench.py 跑了 {LIMIT} 秒還沒結束：次數（number）或人數調小一點")
    raise SystemExit
if p.returncode != 0:
    print("bench.py 當掉了：\n" + "\n".join("      " + ln for ln in p.stderr.strip().splitlines()[-3:]))
elif len(re.findall(r"\d+\.\d+|\d+", p.stdout)) < 2:
    print("bench.py 跑完了，可是沒有印出兩份的時間")
else:
    print("\n".join("      " + ln for ln in p.stdout.strip().splitlines()[:8]))
    print("bench.py 量得到兩份：對")
