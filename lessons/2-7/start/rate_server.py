# 2-7：課程準備的練習匯率站（不用改，也不用看懂）。只開在你自己的電腦上（127.0.0.1），匯率是假的。
#   在帳本資料夾打：uv run lessons/2-7/rate_server.py
#   開著不要關，另開一個終端機跑你的程式；要關掉就回到這個終端機按 Ctrl+C。
#   要金鑰才回答：請求的標頭（headers）要帶 Authorization: Bearer 金鑰。沒帶、帶錯，都回 401。
#   每一次請求記一行到旁邊的 rate_server.log：只記有沒有帶對金鑰，不記金鑰本身。
import json
from datetime import datetime
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlsplit

HOST = "127.0.0.1"
PORT = 8207
PRACTICE_KEY = "pypy-fake-key-0207"   # 練習站發給你的假金鑰（服務那一邊本來就知道自己發出去的金鑰）
RATES = {"USD": 31.5, "JPY": 0.21}    # 假的匯率：1 單位換多少台幣
LOG = Path(__file__).with_name("rate_server.log")


def note(text):
    line = f"{datetime.now():%Y-%m-%d %H:%M:%S} {text}"
    print(line, flush=True)
    with open(LOG, "a", encoding="utf-8") as f:
        f.write(line + "\n")


class Handler(BaseHTTPRequestHandler):
    def send_json(self, status, body, extra=None):
        data = json.dumps(body, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(data)))
        for name, value in (extra or {}).items():
            self.send_header(name, value)
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self):
        url = urlsplit(self.path)
        q = parse_qs(url.query)
        base = q.get("base", [""])[0]
        quote = q.get("quotes", ["TWD"])[0]
        if url.path != "/rates":
            note(f"GET {url.path} → 404 找不到")
            self.send_json(404, {"status": 404, "message": "not found"})
            return
        auth = self.headers.get("Authorization", "")
        if auth != f"Bearer {PRACTICE_KEY}":
            why = "沒帶金鑰" if auth in ("", "Bearer", "Bearer ", "Bearer None") else "金鑰不對"
            note(f"GET /rates {base}→{quote} → 401 {why}")
            self.send_json(401, {"status": 401, "message": "missing or wrong key"}, {"WWW-Authenticate": "Bearer"})
            return
        if base not in RATES or quote != "TWD":
            note(f"GET /rates {base}→{quote} → 422 不認得的幣別")
            self.send_json(422, {"status": 422, "message": "unknown currency"})
            return
        note(f"GET /rates {base}→{quote} → 200 金鑰對了")
        self.send_json(200, [{"date": f"{datetime.now():%Y-%m-%d}", "base": base, "quote": quote, "rate": RATES[base]}])

    def log_message(self, format, *args):
        pass   # 不印預設那種一長串的紀錄，改用上面的 note()


if __name__ == "__main__":
    try:
        server = ThreadingHTTPServer((HOST, PORT), Handler)
    except OSError:
        print(f"{PORT} 這個埠已經有人在用：練習匯率站可能已經開著了，看看另一個終端機。")
        raise SystemExit(1)
    print(f"練習匯率站開好了（假資料，只在你的電腦上）：http://{HOST}:{PORT}")
    print(f"練習站發給你的金鑰：{PRACTICE_KEY}（假的，只在這個練習站有用）")
    print("開著不要關，另開一個終端機跑你的程式。要關掉就按 Ctrl+C。")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print()
        print("練習匯率站關掉了。")
    finally:
        server.server_close()
