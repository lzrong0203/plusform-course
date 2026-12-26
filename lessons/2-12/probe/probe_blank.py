# check 用的小程式（學員不用看）：中間的空白列要跳過，後面的還要繼續讀（這份檔案沒有 BOM、沒有逗號、沒有負號）
from pathlib import Path

from fix import read_card

p = Path(__file__).parent / "probe_blank.csv"
p.write_bytes("消費日,項目,金額\n2026-12-01,超市,300\n,,\n2026-12-02,便當店,120\n,,\n2026-12-03,書店,250\n".encode("utf-8"))
print(read_card(p))
