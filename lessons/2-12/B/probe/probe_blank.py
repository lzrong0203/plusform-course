# check 用的小程式（學員不用看）：中間的空白列要跳過，後面的還要繼續讀（這份檔案沒有 BOM、沒有逗號、沒有負號）
from pathlib import Path

from fix import read_ride

p = Path(__file__).parent / "probe_blank.csv"
p.write_bytes("乘車日,路線,金額\n2026-12-01,公車,45\n,,\n2026-12-02,捷運,60\n,,\n2026-12-03,書店,250\n".encode("utf-8"))
print(read_ride(p))
