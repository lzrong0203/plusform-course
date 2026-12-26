# check 用的小程式（學員不用看）：開頭有 BOM 的檔，讀不讀得到第一欄
from pathlib import Path

from fix import read_ride

p = Path(__file__).parent / "probe_bom.csv"
p.write_bytes(b"\xef\xbb\xbf" + "乘車日,路線,金額\n2026-12-01,公車,45\n2026-12-02,捷運,60\n".encode("utf-8"))
print(read_ride(p))
