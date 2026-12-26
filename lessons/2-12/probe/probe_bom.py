# check 用的小程式（學員不用看）：開頭有 BOM 的檔，讀不讀得到第一欄
from pathlib import Path

from fix import read_card

p = Path(__file__).parent / "probe_bom.csv"
p.write_bytes(b"\xef\xbb\xbf" + "消費日,項目,金額\n2026-12-01,超市,300\n2026-12-02,便當店,120\n".encode("utf-8"))
print(read_card(p))
