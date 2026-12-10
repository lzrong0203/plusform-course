#!/usr/bin/env python3
"""課程網站產生器：把課程資料夾變成靜態網頁，讓 Google 和 AI 搜尋讀得到，再把人帶回 YouTube。

用法（在課程資料夾裡打）：
  python3 site/build.py           產生網站到 site/dist/（首頁、content/site.json 的 pages 列的課頁、技能樹頁、sitemap.xml、robots.txt）
  python3 site/build.py sync      （老師用）先從製作專案更新 site/content/videos.json，再產生
  python3 site/build.py check [課號…]  只跑檢查、印課頁字數，不寫 site/dist/（寫課頁內容時用；給課號就只查那幾頁）

site.json 的 pages 可以先列排程中的課：影片還沒公開時，產生網站會先跳過那一課（公開後 sync 就出現），
check 會用製作稿的說明欄暫代影片資料來檢查（影片 ID 先用 PENDING_ID0）。

只用 Python 內建的功能，Python 3.9 以上都能跑，不連網。
讀的東西：course.json、lessons/<課號>/README.md、docs/route_map.png、site/content/*.json、
site/style.css、site/site.js、site/assets/（吉祥物圖）。設計的由來在 site/DESIGN.md。
site/content/videos.json 由 sync 產生（YouTube ID、上架時間、片長、說明欄定稿裡的章節、作業、重點小抄），
只收已經公開的課，所以公開 repo 也能直接產生網站。
一課分幾支（2026-12-10，2-7 起；key 結尾帶字母 c207a／b／c）：sync 把已公開的幾支合成一課（parts：每支的 ID、片長、章節），
課頁播放器先放第 1 支、章節照支分組、思考站寫 quiz[].part（第幾支）；寫法見 DESIGN.md「一課分幾支」。
"""

from __future__ import annotations

import datetime as dt
import getpass
import html
import json
import math
import os
import re
import shutil
import sys
import textwrap
from pathlib import Path
from urllib.parse import quote

SITE = Path(__file__).resolve().parent
REPO = SITE.parent
CONTENT = SITE / "content"
DIST = SITE / "dist"
TW = dt.timezone(dt.timedelta(hours=8))

# 輸出裡不能出現的字：電腦上的私人路徑、暫存資料夾，以及大陸用語（「着」要寫「著」）。
# 跑的人的帳號名稱和家目錄在執行時才加進來（見 check_text），不寫死在這支公開的程式裡。
FORBIDDEN = ["/Users/", "/home/", "private/tmp", "/var/folders/",
             "着", "視頻", "视频", "默認", "信息", "用戶", "軟件", "文件夾", "代碼", "運行", "質量"]
FORBIDDEN_RE = [re.compile(r"claude-\d+"),                                  # 暫存資料夾的名字
                re.compile(r"[\w.+-]+@[\w-]+\.[A-Za-z]{2,}"),              # email
                re.compile(r"github\.com/(?!lzrong0203/plusform-course)[\w-]+")]  # 課程資料夾以外的 GitHub 帳號
# 課程教材裡的示範路徑（示範帳號 bear），不是私人路徑
TEACHING_PATHS = ["/Users/bear", "/Users/你的名字"]


def load(path: Path):
    return json.loads(path.read_text(encoding="utf-8"))


# ---------------------------------------------------------------- 課表

def course_lessons(course: dict, cfg: dict) -> list:
    """course.json 的課表，插入 0-W 這類不在課表裡的課，並標上每課屬於哪一級。"""
    lessons = [dict(x) for x in course["lessons"]]
    for extra in cfg.get("extra_lessons", []):
        at = next(i for i, x in enumerate(lessons) if x["id"] == extra["after"])
        lessons.insert(at + 1, {"id": extra["id"], "title": extra["title"]})
    ids = [x["id"] for x in lessons]
    for n, lv in enumerate(course["levels"]):
        for x in lessons[ids.index(lv["first"]): ids.index(lv["last"]) + 1]:
            x["level"], x["level_no"] = lv["name"], n
    for i, x in enumerate(lessons):
        x["position"] = i + 1
    return lessons


# ---------------------------------------------------------------- sync（只在製作專案裡用）

KEY_RE = re.compile(r"c(\d)(\d+|w|c\d*)([a-z])?$")   # 結尾的字母：一課分幾支（2026-12-10，2-7 拆成 c207a／b／c）


def key_to_lesson(key: str, cfg: dict):
    for lid, k in cfg.get("video_keys", {}).items():
        if k == key:
            return lid
    m = KEY_RE.match(key)
    if not m:
        return None
    level, rest = m.group(1), m.group(2)
    if rest.isdigit():
        return f"{level}-{int(rest)}"
    if rest == "w":
        return f"{level}-W"
    return f"{level}-C{rest[1:]}"


def key_part(key: str) -> int:
    """c207b → 2（這課的第 2 支）；沒分支的 key → 0"""
    m = KEY_RE.match(key)
    return ord(m.group(3)) - ord("a") + 1 if m and m.group(3) else 0


PART_TAG = re.compile(r"（\d+／\d+）")


def merge_parts(lid: str, items: list, total: int) -> dict:
    """一課分幾支：已公開的幾支合成一課（課頁、首頁課表照課號找）。
    播放器先放第 1 支；章節、片長、導言照各支（parts）；作業、依據取最後一支有的（作業只寫在最後一支、依據最後一支最齊），
    開始前、Windows 這類每支都一樣的取第一支。"""
    items = sorted(items, key=lambda it: it["n"])
    first = items[0]
    merged = {}
    for it in items:
        for k, val in (it.get("desc") or {}).items():
            if k in ("intro", "chapters", "stations"):
                continue
            if k in ("homework_heading", "homework", "sources") or k not in merged:
                merged[k] = val
    merged["intro"] = (first.get("desc") or {}).get("intro", "")
    parts = [{"key": it["key"], "n": it["n"], "youtube_id": it["youtube_id"], "published_at": it["published_at"],
              "duration_s": it["duration_s"], "yt_title": it["yt_title"],
              "desc": {k: (it.get("desc") or {}).get(k) for k in ("intro", "chapters") if (it.get("desc") or {}).get(k)}}
             for it in items]
    return {"youtube_id": first["youtube_id"], "published_at": first["published_at"],
            "duration_s": round(sum(it["duration_s"] for it in items), 2),
            "yt_title": PART_TAG.sub(f"（分 {total} 支）", first["yt_title"]) if PART_TAG.search(first["yt_title"])
            else first["yt_title"],
            "desc": merged, "parts_total": total, "parts": parts}


def parts_total(prod: Path, found: int) -> int:
    """這課總共分幾支：製作稿的總腳本 parts（builder 寫）；讀不到就用已經找到的最大支數"""
    try:
        return max(len(load(prod / "script.json").get("parts") or []), found)
    except (OSError, ValueError):
        return found


def to_sec(stamp: str) -> int:
    sec = 0
    for part in stamp.split(":"):
        sec = sec * 60 + int(part)
    return sec


def parse_description(text: str) -> dict:
    """說明欄定稿 → 章節、作業、重點小抄……（格式各課不完全一樣，找不到的就留空）。"""
    text = text.replace("＜", "<")  # 說明欄不能放半形 <，網頁可以
    paras = [p.strip() for p in re.split(r"\n\s*\n", text.strip()) if p.strip()]
    out = {"intro": paras[0] if paras else ""}
    lines = [ln.strip() for ln in text.splitlines()]
    chapters, in_ch = [], False
    for ln in lines:
        if ln == "章節":
            in_ch = True
            continue
        m = re.match(r"^(\d+(?::\d\d){1,2})\s+(.+)$", ln)
        if in_ch and m:
            chapters.append([to_sec(m.group(1)), m.group(1), m.group(2)])
        elif in_ch and chapters:
            in_ch = False
    out["chapters"] = chapters
    for p in paras:
        if p.startswith("作業"):
            rows = p.splitlines()
            out["homework_heading"] = rows[0]
            out["homework"] = [r.strip() for r in rows[1:] if r.strip()]
    prefixes = {"開始前：": "before", "重點小抄：": "cheatsheet", "依據：": "sources",
                "Windows 的同學：": "windows", "影片裡有": "stations"}
    for ln in lines:
        for pre, name in prefixes.items():
            if ln.startswith(pre) and name not in out:
                body = ln[len(pre):] if pre.endswith("：") else ln
                # 只跟 YouTube 說明欄有關的句子（全形 ＜ 的說明）網頁不需要
                body = "".join(s for s in re.split(r"(?<=。)", body) if "說明欄" not in s)
                out[name] = body.strip()
    return out


def sync(cfg: dict) -> None:
    project = REPO.parent.parent
    registry = project / "analytics" / "videos.json"
    if not registry.exists():
        sys.exit("sync 只能在製作專案裡跑（找不到 analytics/videos.json）")
    now = dt.datetime.now(TW)
    lessons, split = {}, {}
    for v in load(registry):
        key = v.get("key", "")
        attrs = v.get("attributes") or {}
        if attrs.get("series") != cfg["course_name"] and key not in cfg.get("video_keys", {}).values():
            continue
        lid = key_to_lesson(key, cfg)
        pub = v.get("published_at")
        if not lid or not v.get("youtube_id") or not pub:
            continue
        if dt.datetime.fromisoformat(pub) > now:  # 還沒公開的不收（說明欄也還沒公開）
            continue
        item = {"youtube_id": v["youtube_id"], "published_at": pub,
                "duration_s": round(float(attrs.get("duration_s") or 0), 2), "yt_title": v.get("title", "")}
        n = key_part(key)
        if n:   # 一課分幾支：說明欄在 parts/<key>/，先收起來，最後合成一課
            desc = project / "course" / "production" / lid / "parts" / key / "description.txt"
            item.update(key=key, n=n)
            if desc.exists():
                item["desc"] = parse_description(desc.read_text(encoding="utf-8"))
            split.setdefault(lid, []).append(item)
            continue
        desc = project / "course" / "production" / lid / "description.txt"
        if desc.exists():
            item["desc"] = parse_description(desc.read_text(encoding="utf-8"))
        lessons[lid] = item
    for lid, items in split.items():
        lessons[lid] = merge_parts(lid, items, parts_total(project / "course" / "production" / lid,
                                                          max(it["n"] for it in items)))
    data = {"_說明": "由 site/build.py sync 從製作專案產生（只收已公開的課），手改會被蓋掉。",
            "synced_at": now.isoformat(timespec="minutes"), "lessons": dict(sorted(lessons.items()))}
    text = json.dumps(data, ensure_ascii=False, indent=1) + "\n"
    check_text("content/videos.json", text, strict=False)
    (CONTENT / "videos.json").write_text(text, encoding="utf-8")
    print(f"sync：{len(lessons)} 課已公開 → site/content/videos.json")


# ---------------------------------------------------------------- 小工具

def e(s) -> str:
    return html.escape(str(s), quote=True)


class Ctx:
    def __init__(self, cfg, lessons, videos, pages):
        self.cfg, self.lessons, self.videos, self.pages = cfg, lessons, videos, pages
        self.by_id = {x["id"]: x for x in lessons}
        self.base = cfg["base_url"]
        self.hand_chars = set()  # 這一頁用到的手寫字（只下載這幾個字）

    def video(self, lid):
        return self.videos.get(lid)

    def href(self, lid: str, depth: int):
        """課號 → 連結：有課頁連課頁，只有影片連 YouTube，都沒有就 None。"""
        if lid in self.pages:
            return ("../" * depth) + f"{lid}/"
        v = self.video(lid)
        if v:
            return f"https://www.youtube.com/watch?v={v['youtube_id']}"
        return None

    def hand(self, text: str) -> str:
        """手寫字（霞鶩文楷）：只用在學員的筆記，像思考站的標籤。字會記下來，只下載這幾個字。"""
        self.hand_chars.update(text)
        return f'<span class="hand">{e(text)}</span>'


def code_tag(code: str) -> str:
    """行內程式碼：短的整段不折行（手機上 uv run check.py 1-6 不會斷成兩半），長的才可以折。"""
    cls = ' class="nw"' if len(code) <= 24 else ""
    return f"<code{cls}>{e(code)}</code>"


def inline(text: str, ctx: Ctx = None, depth: int = 0) -> str:
    """行內小標記：`程式碼`、**粗體**、[文字](網址)、[[課號|文字]]。其他一律跳脫。"""
    out, pos = [], 0
    pat = re.compile(r"`([^`]+)`|\*\*(.+?)\*\*|\[\[([^\]|]+)\|([^\]]+)\]\]|\[([^\]]+)\]\(([^)]+)\)")
    for m in pat.finditer(text):
        out.append(e(text[pos:m.start()]))
        if m.group(1) is not None:
            out.append(code_tag(m.group(1)))
        elif m.group(2) is not None:
            out.append(f"<strong>{inline(m.group(2), ctx, depth)}</strong>")
        elif m.group(3) is not None:
            url = ctx.href(m.group(3), depth) if ctx else None
            nw = ' class="nw"' if len(m.group(4)) <= 8 else ""  # 「0-8」這種短連結不要斷成「0-／8」
            out.append(f'<a href="{e(url)}"{nw}>{e(m.group(4))}</a>' if url else e(m.group(4)))
        else:
            out.append(f'<a href="{e(m.group(6))}">{e(m.group(5))}</a>')
        pos = m.end()
    out.append(e(text[pos:]))
    return "".join(out)


CODEISH = re.compile(
    r"(uv run [\w./~-]+(?: (?:<|[\w./~-]+))*"            # uv run 指令
    r"|git pull"
    r"|(?<=[；（\s])<(?=[\s，])"                       # 單獨出現的 <
    r"|\.?[A-Za-z_][\w.]*\((?:[^()]|\([^()]*\))*\)"      # len("午餐")、.replace(",", "")
    r"|lessons/[\w./-]+"
    r"|[\w-]+\.(?:txt|py|md))", re.ASCII)  # \w 只算英數，才不會把「叫重新導向」也包進去


def auto_code(text: str) -> str:
    """說明欄的純文字：把指令、函式呼叫、檔名包成 <code>。"""
    out, pos = [], 0
    for m in CODEISH.finditer(text):
        out.append(e(text[pos:m.start()]))
        out.append(code_tag(m.group(0)))
        pos = m.end()
    out.append(e(text[pos:]))
    return "".join(out)


# 程式面板：跟影片一樣，「檔案」是淺色面板加行號，「終端機」（印出來的、要打的指令、錯誤訊息）是黑框。
FILE_EXT = re.compile(r"\.(py|txt|md|csv|json|toml)$")


def file_panel(code: str, label: str = "", lang: str = "python") -> str:
    lines = "\n".join(f'<span class="l">{e(ln)}</span>' for ln in code.split("\n"))
    cap = f"<figcaption>{e(label)}</figcaption>" if label else ""
    cls = f' class="language-{lang}"' if lang else ""
    return f'<figure class="panel file">{cap}<pre><code{cls}>{lines}</code></pre></figure>'


def term_panel(text: str, label: str = "") -> str:
    cap = f"<figcaption>{e(label)}</figcaption>" if label else ""
    return f'<figure class="panel term">{cap}<pre><code>{e(text)}</code></pre></figure>'


def block(code: str, label: str = "", kind: str = "") -> str:
    """沒有標籤的是 Python 程式；標籤是檔名的是檔案；其他（在終端機打、錯誤訊息）是終端機。
    kind="file" 強制淺色面板（不是終端機、也不是檔名的東西，像 AI 畫的資料夾樹）。"""
    if kind == "file":
        return file_panel(code, label, "")
    if not label:
        return file_panel(code)
    if FILE_EXT.search(label):
        return file_panel(code, label, "python" if label.endswith(".py") else "")
    return term_panel(code, label)


def mmss(sec: float) -> str:
    sec = int(round(sec))
    h, rem = divmod(sec, 3600)
    m, s = divmod(rem, 60)
    return f"{h}:{m:02d}:{s:02d}" if h else f"{m}:{s:02d}"


def iso_duration(sec: float) -> str:
    sec = int(round(sec))
    h, rem = divmod(sec, 3600)
    m, s = divmod(rem, 60)
    return "PT" + (f"{h}H" if h else "") + (f"{m}M" if m else "") + f"{s}S"


def jsonld(obj) -> str:
    text = json.dumps(obj, ensure_ascii=False, indent=1).replace("<", "\\u003c")
    return f'<script type="application/ld+json">\n{text}\n</script>'


def org(ctx: Ctx) -> dict:
    c = ctx.cfg
    return {"@type": "Organization", "@id": ctx.base + "#org", "name": c["channel_name"],
            "url": c["channel_url"], "sameAs": [c["channel_url"], c["repo_url"]]}


def h1_html(text: str) -> str:
    """「A：B」的標題，B 盡量整段放在同一行（手機上不會斷成「…AI／時代的…」）。"""
    a, sep, b = text.partition("：")
    return f'{e(a)}：<span class="ib">{e(b)}</span>' if sep else e(text)


def lesson_label(x: dict) -> str:
    return f"{x['id']} {x['title']}"


# 三圈：影片上方進度條的三段顏色。章節名、作業裡寫了「第①圈」就屬於那一圈，其他（前情、作業、技能樹）不屬於任何一圈。
RING_RE = re.compile(r"第([①②③])圈")
CIRCLED = "①②③"


def ring_of(text: str) -> int:
    m = RING_RE.search(text)
    return CIRCLED.index(m.group(1)) + 1 if m else 0


def mascot(ctx: Ctx, name: str, depth: int, cls: str, lazy: bool = True) -> str:
    """吉祥物（site/assets/<name>.webp）：旁邊的字已經說了角色在做什麼，所以 alt 留空。"""
    w, h = MASCOTS[name]
    load_attr = ' loading="lazy"' if lazy else ""
    return (f'<img class="{cls}" src="{"../" * depth}assets/{name}.webp" width="{w}" height="{h}" '
            f'alt=""{load_attr} decoding="async">')


# 吉祥物圖檔的寬高（px）：寫在 img 上，載入時版面不會跳
MASCOTS = {"bear_think": (217, 332), "bear_checklist": (215, 334), "seal_ask": (298, 235), "robot_present": (290, 289)}


# ---------------------------------------------------------------- 共用外框

FONT_MONO = "https://fonts.googleapis.com/css2?family=JetBrains+Mono:wght@400;700&display=swap"
FONT_HAND = "https://fonts.googleapis.com/css2?family=LXGW+WenKai+TC:wght@700&display=swap&text="


def layout(ctx: Ctx, *, title, description, canonical, body, depth, og_image, og_w, og_h,
           og_type="website", ld=None) -> str:
    up = "../" * depth
    c = ctx.cfg
    verify = (f'<meta name="google-site-verification" content="{e(c["google_site_verification"])}">\n'
              if c.get("google_site_verification") else "")
    nav_items = [("全部課程", f"{up}#lessons"), ("技能樹", f"{up}tree/"), ("課程播放清單", c["playlist_url"]),
                 ("課程資料夾（GitHub）", c["repo_url"])]
    nav = "".join(f'<li><a href="{e(h)}">{e(t)}</a></li>' for t, h in nav_items)
    hand = ""
    if ctx.hand_chars:
        chars = "".join(sorted(ctx.hand_chars - set(" ")))
        hand = f'<link rel="stylesheet" href="{e(FONT_HAND + quote(chars))}">\n'
    return f"""<!doctype html>
<html lang="zh-Hant-TW">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(title)}</title>
<meta name="description" content="{e(description)}">
<link rel="canonical" href="{e(canonical)}">
<meta name="color-scheme" content="light dark">
<meta name="theme-color" content="#f1ece2" media="(prefers-color-scheme: light)">
<meta name="theme-color" content="#22201e" media="(prefers-color-scheme: dark)">
{verify}<meta property="og:type" content="{e(og_type)}">
<meta property="og:site_name" content="{e(c['course_name'])}">
<meta property="og:locale" content="zh_TW">
<meta property="og:title" content="{e(title)}">
<meta property="og:description" content="{e(description)}">
<meta property="og:url" content="{e(canonical)}">
<meta property="og:image" content="{e(og_image)}">
<meta property="og:image:width" content="{og_w}">
<meta property="og:image:height" content="{og_h}">
<meta name="twitter:card" content="summary_large_image">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="{e(FONT_MONO)}">
{hand}<link rel="icon" href="{up}favicon.ico" sizes="48x48">
<link rel="icon" type="image/png" sizes="96x96" href="{up}favicon-96.png">
<link rel="apple-touch-icon" href="{up}apple-touch-icon.png">
<link rel="stylesheet" href="{up}style.css">
<script src="{up}site.js" defer></script>
{jsonld(ld) if ld else ""}
</head>
<body>
<a class="skip" href="#main">跳到主要內容</a>
<header class="site-header">
 <div class="wrap">
  <a class="brand" href="{up or './'}">{e(c['course_name'])}</a>
  <nav class="site-nav" aria-label="網站">
   <ul>{nav}</ul>
  </nav>
 </div>
</header>
<main id="main" tabindex="-1">
{body}
</main>
<footer class="site-footer">
 <div class="wrap">
  <p>© 2026 <a href="{e(c['channel_url'])}">{e(c['channel_name'])}</a>。程式碼用 <a href="{e(c['repo_url'])}/blob/main/LICENSE">MIT</a> 授權，教材文字用 <a href="{e(c['repo_url'])}/blob/main/LICENSE-CONTENT.md">CC BY-NC-SA 4.0</a> 授權（課程吉祥物的角色設計除外）。</p>
  <p>課程影片的腳本、畫面與配樂由 AI 協助製作，配音為 AI 語音；這個網站的文字也由 AI 協助整理。</p>
 </div>
</footer>
</body>
</html>
"""


# ---------------------------------------------------------------- 課頁

def ringbar(parts) -> str:
    """影片上方那條三色進度條：parts 是 (長度, 第幾圈)。純圖示，旁邊的章節清單有同樣的資訊。"""
    segs = "".join(f'<span class="r{r}" style="flex-grow:{max(int(n), 1)}"></span>' for n, r in parts)
    return f'<div class="ringbar" aria-hidden="true">{segs}</div>'


# 「看完了」打勾存在哪裡：首頁和課頁的小字都用這一句（Steve 12/02 問過會不會留著）
DONE_NOTE = "只記在這台裝置的這個瀏覽器；換手機或電腦、用無痕視窗、清除瀏覽資料，就不會留著。"

# 從首頁「從 1-6 影片的 8:10 看」來的網址帶 #t=秒數：播放器第一次載入前就停在那一秒，不自動播放。
# 寫在播放器正下方，不放進 site.js（defer）：才不會先載一次 0:00 再換，提示那一行也不會在載入後才把下面擠開。
CUE_FROM_HASH = """<script>
(function () {
  var m = /^#t=(\\d+)$/.exec(location.hash), f = document.getElementById('player'), n = document.getElementById('cue-note');
  if (!m || !f) return;
  var t = +m[1], h = Math.floor(t / 3600), mi = Math.floor(t / 60) % 60, s = t % 60;
  f.src = f.getAttribute('data-src') + '?start=' + t + '&rel=0';
  if (n) n.textContent = '播放器停在 ' + (h ? h + ':' + (mi < 10 ? '0' : '') : '') + mi + ':' + (s < 10 ? '0' : '') + s + '，按播放鍵開始看。';
})();
</script>"""


# 分支的課（2-7 起）：#p=2&t=30 是第 2 支的 30 秒（#t=30 是第 1 支）；每支的影片 ID 在播放器的 data-parts（照順序、空白隔開）
CUE_FROM_HASH_PARTS = """<script>
(function () {
  var m = /^#(?:p=(\\d+)&)?t=(\\d+)$/.exec(location.hash), f = document.getElementById('player'), n = document.getElementById('cue-note');
  if (!m || !f) return;
  var p = +(m[1] || 1), ids = (f.getAttribute('data-parts') || '').split(' '), t = +m[2];
  if (!ids[p - 1]) return;
  var h = Math.floor(t / 3600), mi = Math.floor(t / 60) % 60, s = t % 60;
  f.setAttribute('data-src', 'https://www.youtube-nocookie.com/embed/' + ids[p - 1]);
  f.src = f.getAttribute('data-src') + '?start=' + t + '&rel=0';
  if (n) n.textContent = '播放器停在第 ' + p + ' 支的 ' + (h ? h + ':' + (mi < 10 ? '0' : '') : '') + mi + ':' + (s < 10 ? '0' : '') + s + '，按播放鍵開始看。';
})();
</script>"""


def done_box(lid: str, text: str, hint: str = "") -> str:
    """「看完了」打勾：記在這台裝置的這個瀏覽器（localStorage）。沒有 JavaScript 或讀不到就不顯示（hidden）。"""
    return (f'<label class="check" hidden><input type="checkbox" data-done="{e(lid)}">'
            f'<span>{text}</span></label>{hint}')


def lesson_page(ctx: Ctx, lid: str) -> str:
    ctx.hand_chars = set()
    page = load(CONTENT / f"{lid}.json")
    lint_lesson(lid, page)
    x = ctx.by_id[lid]
    v = ctx.video(lid)
    if not v:
        sys.exit(f"{lid} 還沒有公開的影片，不能產生課頁（先跑 sync）")
    d = v.get("desc", {})
    yid = v["youtube_id"]
    parts = v.get("parts") or []   # 一課分幾支：播放器先放第 1 支（yid 就是第 1 支）
    of = v.get("parts_total") or len(parts)
    url = f"{ctx.base}{lid}/"
    watch = f"https://www.youtube.com/watch?v={yid}"
    embed = f"https://www.youtube-nocookie.com/embed/{yid}"
    depth = 1
    c = ctx.cfg

    # 章節（說明欄定稿；chapter_labels 可以換掉會洩題的章名）。圈數用原本的章名判斷。
    labels = page.get("chapter_labels", {})

    def chapters_of(desc):
        return [(sec, stamp, labels.get(stamp, name), ring_of(name)) for sec, stamp, name in desc.get("chapters", [])]

    def chapter_items(chs, watch_url, attrs=""):
        return "".join(
            f'<li class="r{r}"><a href="{e(watch_url)}&amp;t={sec}s" data-t="{sec}"{attrs}><span class="t">{e(stamp)}</span>'
            f'<span class="n">{e(name)}</span></a></li>' for sec, stamp, name, r in chs)

    def bar_parts(chs, dur):
        ends = [ch[0] for ch in chs[1:]] + [int(dur)]
        return [(end - ch[0], ch[3]) for ch, end in zip(chs, ends)]

    chapters = chapters_of(d)
    ch_items = chapter_items(chapters, watch)
    bar = ringbar(bar_parts(chapters, v["duration_s"])) if chapters else ""
    # 一課分幾支（2026-12-10，2-7 起）：章節照支分組、三色條接成一條；pv＝第幾支 →（影片資料, 章節, YouTube 網址）
    pv = {p["n"]: (p, chapters_of(p.get("desc", {})), f"https://www.youtube.com/watch?v={p['youtube_id']}")
          for p in parts}
    if parts:
        segs = [sg for n in sorted(pv) for sg in bar_parts(pv[n][1], pv[n][0]["duration_s"])]
        bar = ringbar(segs) if segs else ""

    def ring_at(t: int, n: int = 0) -> int:
        r = 0
        for sec, _stamp, _name, ring in (pv[n][1] if n in pv else chapters):
            if sec <= t:
                r = ring
        return r

    # 這課學什麼
    learn = "".join(f"<p>{inline(p, ctx, depth)}</p>" for p in page["learn"])

    # 範例程式（一支短的、有輸出；不逐行解說，那是影片的事）。導覽課、不用電腦的課可以沒有。
    # filename 是存成哪個檔（淺色面板）；code_label 是「在終端機打」這類（黑框）。
    ex = page.get("example")
    example = ""
    if ex:
        ex_note = f'<p>{inline(ex["note"], ctx, depth)}</p>' if ex.get("note") else ""
        left = block(ex["code"], ex["code_label"]) if ex.get("code_label") else file_panel(ex["code"], ex.get("filename", ""))
        example = f"""<section aria-labelledby="h-example">
<h2 id="h-example">{e(ex['title'])}</h2>
<p>{inline(ex['lead'], ctx, depth)}</p>
<div class="pair">
{left}
{term_panel(ex['output'], ex.get('output_label', '印出來'))}
</div>
{ex_note}
</section>"""

    # 先猜再看：只放題目和選項，答案在影片裡（按了播放器停在那一秒，由觀眾自己按播放）
    qs = []
    for i, q in enumerate(page.get("quiz", []), 1):
        qn = int(q.get("part", 1)) if parts else 0   # 分支的課：quiz[].part＝第幾支、t 是那一支的秒數
        if (parts and not 1 <= qn <= of) or (not parts and "part" in q):
            sys.exit(f"{lid} quiz 第 {i} 題的 part 不對（{q.get('part')}）：分支的課寫 1～{of}，沒分支的課不寫")
        r = ring_at(q["t"], qn)
        if not parts:
            go = (f'<p class="st-go"><a class="go" href="{e(watch)}&amp;t={q["t"]}s" data-t="{q["t"]}">'
                  f'從影片 {mmss(q["t"])} 看這一題</a></p>')
        elif qn in pv:
            qv = pv[qn][0]["youtube_id"]
            go = (f'<p class="st-go"><a class="go" href="{e(pv[qn][2])}&amp;t={q["t"]}s" data-t="{q["t"]}" '
                  f'data-v="{e(qv)}" data-pn="{qn}">從第 {qn} 支 {mmss(q["t"])} 看這一題</a></p>')
        else:
            go = f'<p class="st-go soon">第 {qn} 支影片準備中</p>'

        opts = ""
        if q.get("options"):
            opts = '<ol class="opts" type="A">' + "".join(f"<li>{e(o)}</li>" for o in q["options"]) + "</ol>"
        code2 = block(q["code2"], q.get("code2_label", ""), q.get("code2_kind", "")) if q.get("code2") else ""
        lead = f"<p>{inline(q['lead'], ctx, depth)}</p>" if q.get("lead") else ""
        ring_txt = f'<span class="st-ring">第{CIRCLED[r - 1]}圈</span>' if r else ""
        qs.append(f"""<li class="station r{r}" id="q{i}">
<h3 class="st-q"><span class="st-tag">{ctx.hand(f'第 {i} 題')}{ring_txt}</span><span class="vh">：</span>{e(q['q'])}</h3>
{lead}
{block(q['code'], q.get('code_label', ''), q.get('code_kind', '')) if q.get('code') else ''}
{code2}{opts}
{go}
</li>""")
    quiz = f"""<section aria-labelledby="h-quiz" class="quiz-sec">
<div class="sec-head"><h2 id="h-quiz">先猜再看：影片裡的思考站</h2>{mascot(ctx, 'bear_think', depth, 'sec-mascot')}</div>
<p>{inline(page['quiz_intro'], ctx, depth)}</p>
<ol class="stations">{''.join(qs)}</ol>
</section>""" if qs else ""

    # 作業（影片裡「暫停，換你做作業」那張螢光筆卡）。有 lessons/<課號>/README.md 的課放 README 第 3 節的起點指令；
    # 沒有 README 的課（0-1、0-2 這類，只要紙筆或看完寫下來）只有 content 寫了 homework_rows 才有作業段。
    lesson_dir = REPO / "lessons" / lid
    readme_file = lesson_dir / "README.md"
    has_readme = readme_file.exists()
    readme = readme_file.read_text(encoding="utf-8") if has_readme else ""
    has_hw = has_readme or bool(page.get("homework_rows"))
    m = re.search(r"^## 3\..*?```(?:bash)?\n(.*?)```", readme, re.S | re.M)
    start_cmds = textwrap.dedent(m.group(1)).strip() if m else ""  # README 裡的程式區塊可能整段縮排
    hw_rows = []
    # 說明欄的作業每一條都很長；課頁可以用 homework_rows 寫短版（一圈一句，完整步驟連到 README）
    for h in page.get("homework_rows") or (d.get("homework", []) if has_readme else []):
        if h.startswith("做完"):
            continue
        h = re.sub(r"^[一二三四五六七八九十]、", "", h)
        r = ring_of(h)
        head, sep, rest = h.partition("：")
        fmt = (lambda t: inline(t, ctx, depth)) if "`" in h else auto_code  # 寫了 `…` 就照標記，沒寫就自動找指令和檔名
        text = f"<strong>{e(head)}</strong>：{fmt(rest)}" if sep and len(head) <= 8 else fmt(h)
        hw_rows.append(f'<li class="r{r}">{text}</li>')
    hw_done = next((h for h in d.get("homework", []) if h.startswith("做完")), "") if has_readme else ""
    gh = c["repo_url"] + "/blob/main/lessons/" + lid
    links = [(f"{gh}/README.md", f"{lid} 作業的完整步驟（README.md）")] if has_readme else []
    if (lesson_dir / "補充.md").exists():  # supplement：補充.md 裡有什麼（每課不一樣）
        links.append((f"{gh}/{quote('補充.md')}", "補充：" + page.get("supplement", "影片沒放進來的細節（補充.md）")))
    hw_links = "".join(f'<li><a href="{e(h)}">{e(t)}</a></li>' for h, t in links)
    hw_min = f"：大約 {page['homework_minutes']} 分鐘" if page.get("homework_minutes") else ""
    homework = "" if not has_hw else f"""<section aria-labelledby="h-homework" class="homework">
<h2 id="h-homework">作業{hw_min}</h2>
<p>{inline(page['homework_lead'], ctx, depth)}</p>
{term_panel(start_cmds, '在終端機打') if start_cmds else ''}
<ol class="hw">{''.join(hw_rows)}</ol>
{f'<p class="hw-ask">{inline(page["homework_ask"], ctx, depth)}</p>' if page.get('homework_ask') else ''}
{f'<p>{auto_code(hw_done)}</p>' if hw_done else ''}
{f'<p class="aside-note"><strong>Windows 的同學：</strong>{(inline(page["windows"], ctx, depth) if "`" in page["windows"] else auto_code(page["windows"])) if page.get("windows") else auto_code(d["windows"])}</p>' if page.get('windows') or d.get('windows') else ''}
<ul class="link-list">{hw_links}</ul>
</section>"""
    more = f'<ul class="link-list">{hw_links}</ul>' if hw_links and not has_hw else ""  # 沒有作業段的課，補充放在重點整理下面

    # 重點整理：3–5 句一句話的重點（給搜尋和 AI 引用），不放逐題詳解；完整程式連到課程資料夾
    kp = "".join(f"<li>{inline(s, ctx, depth)}</li>" for s in page["key_points"])
    refs = "".join(
        f'<li>{e(rf["text"])}：<a href="{e(c["repo_url"] + "/blob/main/" + rf["path"])}" class="nw">{e(rf["path"])}</a>'
        f'{"（" + e(rf["note"]) + "）" if rf.get("note") else ""}</li>' for rf in page.get("reference", []))
    notes = f"""<section aria-labelledby="h-notes">
<h2 id="h-notes">重點整理</h2>
<details class="notes">
<summary>看完影片再打開：這一課的重點</summary>
<div class="notes-body">
<ul class="notes-list key-points">{kp}</ul>
{f'<ul class="link-list">{refs}</ul>' if refs else ''}
</div>
</details>
{more}
</section>"""

    # 上一課／下一課
    i = [y["id"] for y in ctx.lessons].index(lid)

    def pager_item(y, rel):
        word = "上一課" if rel == "prev" else "下一課"
        if y is None:
            return f'<span class="pager-empty {rel}"></span>'
        href = ctx.href(y["id"], depth)
        where = "" if (href and y["id"] in ctx.pages) else ("（YouTube）" if href else "（影片準備中）")
        inner = f'<span class="label">{word}{e(where)}</span><span class="name">{e(lesson_label(y))}</span>'
        if href:
            return f'<a class="{rel}" href="{e(href)}" rel="{rel}">{inner}</a>'
        return f'<div class="{rel} soon">{inner}</div>'

    prev_x = ctx.lessons[i - 1] if i > 0 else None
    next_x = ctx.lessons[i + 1] if i + 1 < len(ctx.lessons) else None
    pager = (f'<nav class="pager" aria-label="上一課與下一課">{pager_item(prev_x, "prev")}'
             f'{pager_item(next_x, "next")}</nav>')

    sources = (f'<p class="sources"><strong>依據：</strong>{e(d["sources"])}</p>' if d.get("sources") else "")
    level_href = f"../#level-{x['level_no']}"
    vlen = mmss(v["duration_s"])
    if parts:
        vlen = f"{of} 支・共 {vlen}" if len(pv) >= of else f"{of} 支（已上架 {len(pv)} 支）"
    facts = [("級別", x.get("level", "")), ("影片", vlen),
             ("作業", f"約 {page['homework_minutes']} 分鐘" if has_hw and page.get("homework_minutes") else ""),
             ("費用", "免費")]
    facts_html = "".join(f"<div><dt>{e(k)}</dt><dd>{e(val)}</dd></div>" for k, val in facts if val)
    tree_link = (f'<p class="tree-link">這一課的兩片葉子在<a href="../tree/">你的技能樹</a>上：作業全對以後，'
                 f'改天答對回顧題就會長出來。</p>' if has_review(lid) else "")
    done = done_box(lid, "我看完這一課了",
                    f'<span class="check-hint" hidden>首頁的課表也會跟著打勾。打勾{e(DONE_NOTE)}</span>')
    # 看影片那一欄：沒分支跟以前一樣；分支的課列出每一支（照順序、還沒公開的寫準備中），章節照支分組
    side_links = (f'<ul class="yt-link"><li><a href="{e(watch)}">在 YouTube 看這一課</a></li>'
                  f'<li><a href="{e(c["playlist_url"])}">整門課的播放清單</a></li></ul>')
    side_chapters = f'<ol class="chapters" aria-labelledby="h-chapters">{ch_items}</ol>'
    player_title, player_data, cue = e(lesson_label(x)), "", CUE_FROM_HASH
    if parts:
        yt_parts = "｜".join(f'<a href="{e(pv[n][2])}">第 {n} 支</a>' if n in pv else f"第 {n} 支（準備中）"
                            for n in range(1, of + 1))
        side_links = (f'<p class="parts-note">這一課分成 {of} 支影片，照順序看。</p>'
                      f'<ul class="yt-link"><li>在 YouTube 看：{yt_parts}</li>'
                      f'<li><a href="{e(c["playlist_url"])}">整門課的播放清單</a></li></ul>')
        groups = []
        for n in range(1, of + 1):
            if n not in pv:
                groups.append(f'<li class="part soon"><h3 class="part-h" id="part-{n}">第 {n} 支'
                              f'<span class="part-d">準備中</span></h3></li>')
                continue
            pvid = pv[n][0]["youtube_id"]
            items = chapter_items(pv[n][1], pv[n][2], f' data-v="{e(pvid)}" data-pn="{n}"')
            groups.append(f'<li class="part"><h3 class="part-h" id="part-{n}">第 {n} 支'
                          f'<span class="part-d">{mmss(pv[n][0]["duration_s"])}</span></h3>'
                          f'<ol class="chapters" aria-labelledby="part-{n}">{items}</ol></li>')
        side_chapters = f'<ol class="parts" aria-labelledby="h-chapters">{"".join(groups)}</ol>'
        player_title += f"（分 {of} 支）"
        player_data = f' data-parts="{e(" ".join(pv[n][0]["youtube_id"] for n in sorted(pv)))}"'
        cue = CUE_FROM_HASH_PARTS
    body = f"""<div class="wrap">
<nav class="crumbs" aria-label="目前位置"><ol>
<li><a href="../">{e(c['course_name'])}</a></li>
<li><a href="{level_href}">{e(x.get('level', ''))}</a></li>
<li aria-current="page">{e(lid)}</li>
</ol></nav>
<p class="lesson-id"><span class="pill">{e(lid)}</span><span class="lesson-title">{e(x['title'])}</span></p>
<h1>{e(page['h1'])}</h1>
<dl class="facts">{facts_html}</dl>

<div class="player">
 <div class="player-video">
  <iframe id="player" name="player" src="{e(embed)}?rel=0" data-src="{e(embed)}"{player_data} width="1280" height="720"
   title="YouTube 影片：{player_title}" loading="eager"
   allow="accelerometer; clipboard-write; encrypted-media; gyroscope; picture-in-picture; web-share"
   referrerpolicy="strict-origin-when-cross-origin" allowfullscreen></iframe>
  <p class="cue-note" id="cue-note" role="status"></p>
  {cue}
 </div>
 <aside class="player-side" aria-label="看影片">
  <p class="watch-tip">{inline(page['watch_tip'], ctx, depth)}</p>
  {side_links}
  <h2 class="chapters-h" id="h-chapters">章節</h2>
  {bar}
  {side_chapters}
 </aside>
 <section aria-labelledby="h-learn" class="player-learn">
 <h2 id="h-learn">這一課學什麼</h2>
 {learn}
 </section>
</div>

<div class="article">
{example}
{quiz}
{homework}
{notes}
<div class="done-row">{done}</div>
{tree_link}
{pager}
{sources}
</div>
</div>"""

    o = org(ctx)

    def video_ld(vid_ref, name, about, vid, published, dur, watch_url, chs):
        clips = []
        for n, (sec, _stamp, cname, _r) in enumerate(chs):
            end = chs[n + 1][0] if n + 1 < len(chs) else int(dur)
            clips.append({"@type": "Clip", "name": cname, "startOffset": sec, "endOffset": end,
                          "url": f"{watch_url}&t={sec}s"})
        return {"@type": "VideoObject", "@id": vid_ref, "name": name, "description": about,
                "thumbnailUrl": [f"https://i.ytimg.com/vi/{vid}/maxresdefault.jpg", f"https://i.ytimg.com/vi/{vid}/hqdefault.jpg"],
                "uploadDate": published, "duration": iso_duration(dur),
                "embedUrl": f"https://www.youtube.com/embed/{vid}", "url": watch_url, "inLanguage": "zh-TW",
                "author": {"@id": o["@id"]}, "hasPart": clips}

    thumbs = [f"https://i.ytimg.com/vi/{yid}/maxresdefault.jpg", f"https://i.ytimg.com/vi/{yid}/hqdefault.jpg"]
    if parts:   # 一支一個 VideoObject（#video-1、#video-2…）
        vlds = [video_ld(url + f"#video-{n}", pv[n][0]["yt_title"],
                         (pv[n][0].get("desc") or {}).get("intro") or page["meta_description"], pv[n][0]["youtube_id"],
                         pv[n][0]["published_at"], pv[n][0]["duration_s"], pv[n][2], pv[n][1]) for n in sorted(pv)]
        vref = [{"@id": vl["@id"]} for vl in vlds]
    else:
        vlds = [video_ld(url + "#video", v["yt_title"], d.get("intro") or page["meta_description"], yid,
                         v["published_at"], v["duration_s"], watch, chapters)]
        vref = {"@id": url + "#video"}
    ld = {"@context": "https://schema.org", "@graph": [
        o,
        {"@type": "Course", "@id": ctx.base + "#course", "name": c["course_name"], "url": ctx.base,
         "provider": {"@id": o["@id"]}, "inLanguage": "zh-TW", "isAccessibleForFree": True},
        *vlds,
        {"@type": "LearningResource", "@id": url + "#lesson", "name": lesson_label(x),
         "headline": page["h1"], "description": page["meta_description"], "url": url,
         "learningResourceType": "lesson", "educationalLevel": "beginner", "inLanguage": "zh-TW",
         "isAccessibleForFree": True, "teaches": page.get("teaches", []), "position": x["position"],
         "dateModified": page["updated"], "license": "https://creativecommons.org/licenses/by-nc-sa/4.0/",
         "author": {"@id": o["@id"]}, "isPartOf": {"@id": ctx.base + "#course"}, "video": vref},
        {"@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": c["course_name"], "item": ctx.base},
            {"@type": "ListItem", "position": 2, "name": lesson_label(x), "item": url}]},
    ]}
    return layout(ctx, title=page["seo_title"] + page.get("title_suffix", ""), description=page["meta_description"],
                  canonical=url, body=body, depth=depth, og_image=thumbs[0], og_w=1280, og_h=720,
                  og_type="video.other", ld=ld)


# ---------------------------------------------------------------- 首頁

GATE_RE = re.compile(r"檢核站|關卡")


def hero_station(ctx: Ctx, s: dict, depth: int) -> str:
    """首頁開頭的一題思考站：黑框就是「打開看答案」，答案只在 details 裡。"""
    opts = "".join(f"<li>{e(o)}</li>" for o in s["options"])
    answer = "".join(f"<p>{inline(t, ctx, depth)}</p>" for t in s["answer"])
    hook = s.get("hook")
    if hook:
        # 揭曉後的鉤子：下一個問題留給影片，連到課頁並讓播放器停在那一秒（沒有課頁就連 YouTube 的那一秒）
        lid, t = hook["lesson"], int(hook["t"])
        pn = int(hook.get("part", 1))   # 分支的課：hook.part＝第幾支
        v = ctx.video(lid)
        if lid in ctx.pages:
            href = f"{ctx.href(lid, depth)}#{f'p={pn}&' if pn > 1 else ''}t={t}"
        elif v:
            hv = next((p["youtube_id"] for p in v.get("parts", []) if p["n"] == pn), v["youtube_id"])
            href = f"https://www.youtube.com/watch?v={hv}&t={t}s"
        else:
            sys.exit(f"home.json 的 hook 連到 {lid}，可是它還沒有影片")
        where = f"第 {pn} 支" if pn > 1 else "影片"
        answer += (f'<p class="st-hook"><strong>{e(hook["lead"])}</strong>{e(hook["q"])}'
                   f'<a href="{e(href)}">從 {e(lid)} {where}的 {mmss(t)} 看</a></p>')
    return f"""<section class="station hero-station r1" aria-labelledby="h-station">
{mascot(ctx, 'bear_think', depth, 'st-mascot', lazy=False)}
<h2 class="st-q" id="h-station"><span class="st-tag">{ctx.hand(s['label'])}</span><span class="vh">：</span>{e(s['q'])}</h2>
<p>{inline(s['lead'], ctx, depth)}</p>
{file_panel(s['code'], s.get('filename', ''))}
<div class="opts-row"><ol class="opts" type="A">{opts}</ol><p class="st-note">{ctx.hand(s['note'])}</p></div>
<details class="reveal">
<summary><span class="closed">猜好了，打開看答案</span><span class="opened">收起答案</span></summary>
<div class="reveal-body">
{term_panel(s['output'])}
{answer}
</div>
</details>
</section>"""


def home_page(ctx: Ctx) -> str:
    ctx.hand_chars = set()
    h = load(CONTENT / "home.json")
    c = ctx.cfg
    depth = 0

    def paras(items):
        return "".join(f"<p>{inline(p, ctx, depth)}</p>" for p in items)

    who = "".join(f"<li>{inline(w, ctx, depth)}</li>" for w in h["who"])
    rings = "".join(
        f'<li class="ring r{n}">{mascot(ctx, r["mascot"], depth, "ring-mascot")}'
        f'<div class="ring-text"><h3>{e(r["name"])}</h3><p class="cast">{e(r["cast"])}</p>'
        f'<p>{inline(r["text"], ctx, depth)}</p></div></li>'
        for n, r in enumerate(h["rounds"], 1))
    trunk, *branches = h["routes"]
    routes = (f'<div class="trunk"><h3>{e(trunk["name"])}</h3><p>{inline(trunk["text"], ctx, depth)}</p></div>'
              '<ul class="branches">' + "".join(
                  f'<li><h3>{e(r["name"])}</h3><p>{inline(r["text"], ctx, depth)}</p></li>' for r in branches)
              + "</ul>")
    start = "".join(f"<li>{inline(s, ctx, depth)}</li>" for s in h["start"])

    # 全部課程（照級分組；還沒有影片的級收起來）
    levels = []
    for x in ctx.lessons:
        if x.get("level_no") is None:
            continue
        if not levels or levels[-1][0] != x["level_no"]:
            levels.append((x["level_no"], x["level"], []))
        levels[-1][2].append(x)
    groups = []
    live_total = total = 0
    for no, name, items in levels:
        rows, live = [], 0
        for x in items:
            v = ctx.video(x["id"])
            lid = x["id"]
            gate = " gate" if GATE_RE.search(x["title"]) else ""
            if v:
                live += 1
                yt = re.split(r"｜AI 時代的 Python 零基礎課", v["yt_title"])[0]
                sub = "" if yt.startswith(x["title"]) else f'<span class="sub">{e(yt)}</span>'
                if lid in ctx.pages:
                    href = f"{lid}/"
                    title = f'<a href="{e(href)}">{e(x["title"])}</a> <span class="tag">課頁</span>'
                else:
                    href = f"https://www.youtube.com/watch?v={v['youtube_id']}"
                    title = f'<a href="{e(href)}">{e(x["title"])}<span class="vh">（YouTube 影片）</span></a>'
                check = done_box(lid, f'<span class="check-text">看完了<span class="vh">：{e(lid)}</span></span>')
                rows.append(f'<li class="lesson live{gate}" data-id="{e(lid)}" data-href="{e(href)}">'
                            f'<span class="num">{e(lid)}</span><div class="body">{title}{sub}</div>{check}</li>')
            else:
                rows.append(f'<li class="lesson soon{gate}" data-id="{e(lid)}"><span class="num">{e(lid)}</span>'
                            f'<div class="body"><span class="title-soon">{e(x["title"])}</span></div>'
                            f'<span class="status">準備中</span></li>')
        live_total += live
        total += len(items)
        pct = round(100 * live / len(items), 1)
        lst = f'<ol class="lesson-list">{"".join(rows)}</ol>'
        if not live:
            lst = (f'<details class="level-more"><summary>展開這一級的 {len(items)} 課課表</summary>{lst}</details>')
        groups.append(f'<section class="level" aria-labelledby="level-{no}">'
                      f'<div class="level-head"><h3 id="level-{no}">{e(name)}</h3>'
                      f'<p class="level-meta">已上架 {live}／{len(items)} 課<span class="mine" hidden></span></p>'
                      f'<div class="meter" aria-hidden="true"><span style="width:{pct}%"></span></div></div>'
                      f'{lst}</section>')
    all_pct = round(100 * live_total / total, 1)

    first = ctx.href("0-1", depth) or c["playlist_url"]
    body = f"""<div class="hero-band">
<div class="wrap hero">
<div class="hero-text">
<h1>{h1_html(h['h1'])}</h1>
<p class="lead">{inline(h['lead'], ctx, depth)}</p>
<ul class="actions">
<li><a class="btn primary" href="{e(first)}">從 0-1 課程導覽開始看</a></li>
<li><a class="btn" href="{e(c['playlist_url'])}">課程播放清單</a></li>
<li><a class="btn" href="{e(c['repo_url'])}">課程資料夾（GitHub）</a></li>
</ul>
<p class="resume" id="resume" hidden></p>
</div>
{hero_station(ctx, h['hero_station'], depth)}
</div>
</div>

<div class="wrap">
<div class="two-col">
<section aria-labelledby="h-about">
<h2 id="h-about">這門課在教什麼</h2>
{paras(h['about'])}
</section>
<section aria-labelledby="h-who">
<h2 id="h-who">給誰</h2>
<ul class="notes-list">{who}</ul>
</section>
</div>

<section aria-labelledby="h-rounds" class="rings-sec">
<h2 id="h-rounds">每一課都練三圈</h2>
<ol class="rings">{rings}</ol>
<p class="article">{inline(h['rounds_note'], ctx, depth)}</p>
</section>

<section aria-labelledby="h-routes">
<h2 id="h-routes">依目標選路線</h2>
<p class="article">{inline(h['routes_intro'], ctx, depth)}</p>
<figure class="route-map">
<img src="route_map.png" width="1600" height="1180" alt="{e(h['route_alt'])}" loading="lazy" decoding="async">
</figure>
<div class="routes">{routes}</div>
</section>

<section aria-labelledby="lessons" class="all-lessons">
<h2 id="lessons" tabindex="-1">全部課程</h2>
<div class="progress">
<p>已上架 <strong>{live_total}</strong> 課，全部 {total} 課。<span id="mine-total" hidden></span> <a href="tree/">看你的技能樹</a></p>
<div class="meter big" aria-hidden="true"><span style="width:{all_pct}%"></span></div>
</div>
<p class="article">其他的影片陸續上架；每一課的作業已經先放在<a href="{e(c['repo_url'])}">課程資料夾</a>裡。標了「課頁」的課，點標題看影片章節、思考站題目和作業。</p>
<p class="check-hint article" hidden>看完的課可以打勾，{e(DONE_NOTE)}</p>
{''.join(groups)}
</section>

<div class="two-col">
<section aria-labelledby="h-start">
<h2 id="h-start">怎麼開始</h2>
<ol class="notes-list">{start}</ol>
<p>完整步驟在<a href="{e(c['repo_url'])}#第一次使用0-5-那一課會一步一步帶你做">課程資料夾的說明</a>。</p>
</section>
<section aria-labelledby="h-cost">
<h2 id="h-cost">費用</h2>
<p>{inline(h['cost'], ctx, depth)}</p>
</section>
</div>
</div>"""

    o = org(ctx)
    parts = []
    for x in ctx.lessons:
        v = ctx.video(x["id"])
        if v:
            parts.append({"@type": "LearningResource", "name": lesson_label(x), "position": x["position"],
                          "url": ctx.base + f"{x['id']}/" if x["id"] in ctx.pages else
                          f"https://www.youtube.com/watch?v={v['youtube_id']}"})
    ld = {"@context": "https://schema.org", "@graph": [
        o,
        {"@type": "WebSite", "@id": ctx.base + "#website", "name": c["course_name"], "url": ctx.base,
         "inLanguage": "zh-TW", "publisher": {"@id": o["@id"]}},
        {"@type": "Course", "@id": ctx.base + "#course", "name": c["course_name"], "url": ctx.base,
         "description": h["meta_description"], "provider": {"@id": o["@id"]}, "inLanguage": "zh-TW",
         "educationalLevel": "beginner", "isAccessibleForFree": True,
         "offers": {"@type": "Offer", "category": "Free", "price": 0, "priceCurrency": "TWD"},
         "hasCourseInstance": {"@type": "CourseInstance", "courseMode": "Online"},
         "hasPart": parts},
    ]}
    return layout(ctx, title=h["seo_title"], description=h["meta_description"], canonical=ctx.base, body=body,
                  depth=depth, og_image=ctx.base + "route_map.png", og_w=1600, og_h=1180, ld=ld)


# ---------------------------------------------------------------- 檢查與輸出

def check_text(name: str, text: str, strict: bool = True) -> list:
    for ok in TEACHING_PATHS:
        text = text.replace(ok, "")
    words = list(FORBIDDEN)
    if not os.environ.get("CI"):  # 在自己的電腦上跑：帳號名稱和家目錄也不能出現（GitHub Actions 上不用查）
        words += [getpass.getuser(), str(Path.home())]
    problems = [f"{name}：出現「{w}」" for w in words if w and w in text]
    problems += [f"{name}：出現「{m.group(0)}」" for pat in FORBIDDEN_RE for m in pat.finditer(text)]
    if problems and strict:
        sys.exit("不能輸出：\n  " + "\n  ".join(problems))
    for p in problems:
        print("警告：" + p)
    return problems


# 課頁導流原則（DESIGN.md）：課頁把人帶去看影片，不取代影片。第二版 1-6 課頁可見文字 4,203 字（影片旁白約 4,400 字），
# 第三版的目標是一半左右；頁首、麵包屑、上一課下一課、依據、頁尾這些每頁都有的約 600 字也算在內。
# 超過 TARGET 印警告，超過 MAX 不輸出。
# 2026-12-06 加技能樹入口（頁首導覽「技能樹」＋課頁一行連結，約 40 字，每頁都有的部分），目標和上限跟著加 40：課頁內容的份量不變
LESSON_TEXT_TARGET = 2340
LESSON_TEXT_MAX = 2840
LESSON_LIMITS = {"learn": 160, "key_point": 50, "quiz_lead": 40, "example_note": 50, "example_lines": 8,
                 "homework_row": 60}
OLD_FIELDS = {"answers": "逐題詳解", "notes": "完整程式和作業提示", "notes_intro": "答案區的說明"}


def plain(text: str) -> str:
    """行內標記拿掉以後的字（算字數用）。"""
    text = re.sub(r"\[\[[^\]|]+\|([^\]]+)\]\]|\[([^\]]+)\]\([^)]+\)", lambda m: m.group(1) or m.group(2), text)
    return re.sub(r"\s+", "", text.replace("**", "").replace("`", ""))


def lint_lesson(lid: str, page: dict) -> None:
    """課頁內容的硬規則：不放解答、重點只留幾句、每一段有上限。寫法見 DESIGN.md「課頁導流原則」。"""
    L, errs = LESSON_LIMITS, []
    for k, what in OLD_FIELDS.items():
        if k in page:
            errs.append(f"有「{k}」欄位（{what}）：課頁不放，留給影片和課程資料夾")
    kp = page.get("key_points", [])
    if not 3 <= len(kp) <= 5:
        errs.append(f"key_points 要 3 到 5 句（現在 {len(kp)} 句）")
    errs += [f"key_points 第 {i} 句 {len(plain(s))} 字，上限 {L['key_point']}" for i, s in enumerate(kp, 1)
             if len(plain(s)) > L["key_point"]]
    n = sum(len(plain(p)) for p in page.get("learn", []))
    if n > L["learn"]:
        errs.append(f"learn 合計 {n} 字，上限 {L['learn']}")
    ex = page.get("example", {})
    if len(ex.get("code", "").split("\n")) > L["example_lines"]:
        errs.append(f"example 的程式超過 {L['example_lines']} 行")
    if len(plain(ex.get("note", ""))) > L["example_note"]:
        errs.append(f"example 的 note 超過 {L['example_note']} 字（一句就好，逐行解說是影片的事）")
    errs += [f"homework_rows 第 {i} 條 {len(plain(h))} 字，上限 {L['homework_row']}"
             for i, h in enumerate(page.get("homework_rows", []), 1) if len(plain(h)) > L["homework_row"]]
    for i, q in enumerate(page.get("quiz", []), 1):
        bad = [k for k in ("answer", "answers", "explain", "output") if k in q]
        if bad:
            errs.append(f"quiz 第 {i} 題有 {'、'.join(bad)}：思考站的答案在影片裡，不放在課頁")
        if not q.get("spoilers"):
            errs.append(f"quiz 第 {i} 題要寫 spoilers（洩答案的字，build.py 拿來檢查）")
        if len(plain(q.get("lead", ""))) > L["quiz_lead"]:
            errs.append(f"quiz 第 {i} 題的 lead 超過 {L['quiz_lead']} 字")
    if errs:
        sys.exit(f"不能輸出 {lid} 課頁（DESIGN.md「課頁導流原則」）：\n  " + "\n  ".join(errs))


def visible_text(doc: str) -> str:
    """<body> 裡看得到的字（拿掉標籤、script、空白）。details 收起來的也算。"""
    m = re.search(r"<body.*?</body>", doc, re.S)
    body = re.sub(r"<(script|style)\b.*?</\1>", "", m.group(0) if m else doc, flags=re.S)
    return re.sub(r"\s+", "", html.unescape(re.sub(r"<[^>]+>", "", body)))


def check_answers(ctx: Ctx, pages: list, files: dict) -> None:
    """答案只能出現在「看完再打開」的 details 裡：首頁那題在 details.reveal，課頁只能在重點整理（details.notes），
    或完全不出現。title、h1、meta、JSON-LD、思考站、其他內文都不能有。"""
    probes = []
    hs = load(CONTENT / "home.json").get("hero_station")
    if hs:
        probes.append(("index.html", r"<details class=\"reveal\">.*?</details>", [hs["answer"][0].split("。")[0]]))
    for lid in pages:
        page = load(CONTENT / f"{lid}.json")
        words = ["答案是"] + [s for q in page.get("quiz", []) for s in q.get("spoilers", [])]
        probes.append((f"{lid}/index.html", r"<details class=\"notes\">.*?</details>", words))
    for name, allowed, words in probes:
        rest = re.sub(allowed, "", files[name], flags=re.S)
        texts = [html.unescape(rest), visible_text(rest)]
        for w in words:
            if w and any(w in t or re.sub(r"\s+", "", w) in t for t in texts):
                sys.exit(f"不能輸出：{name} 在「看完再打開」以外的地方出現了答案「{w}」")


def report_length(pages: list, files: dict) -> None:
    """產生時印出課頁可見字數（含收起來的重點整理），超過目標就提醒。"""
    for lid in pages:
        doc = files[f"{lid}/index.html"]
        n = len(visible_text(doc))
        k = sum(len(visible_text(d)) for d in re.findall(r"<details class=\"notes\">.*?</details>", doc, re.S))
        print(f"{lid} 課頁可見字數 {n:,}（其中重點整理 {k:,}；目標 {LESSON_TEXT_TARGET:,} 以下）")
        if n > LESSON_TEXT_MAX:
            sys.exit(f"不能輸出：{lid} 課頁 {n:,} 字，超過上限 {LESSON_TEXT_MAX:,}（會取代影片，見 DESIGN.md「課頁導流原則」）")
        if n > LESSON_TEXT_TARGET:
            print(f"警告：{lid} 課頁超過目標 {LESSON_TEXT_TARGET:,} 字，看看哪一段在重講影片")


PENDING_ID = "PENDING_ID0"  # 還沒公開的課在 check 時暫用的影片 ID（跟真的一樣 11 個字）


def preview_video(lid: str):
    """還沒公開的課：用製作稿（course/production/<課號>/）的說明欄和腳本標題做一份暫代的影片資料，只給 check 用。
    公開 repo 裡沒有製作稿，回 None（那就跳過這課）。"""
    prod = REPO.parent / "production" / lid
    desc = prod / "description.txt"
    if not desc.exists() and not (prod / "parts").is_dir():
        return None
    try:
        sc = load(prod / "script.json")
    except (OSError, ValueError):
        sc = {}
    if sc.get("parts"):   # 一課分幾支：每支用 parts/<key>/ 的說明欄和腳本（影片 ID 先用 PENDING_ID0、1、2…）
        items = []
        for i, pt in enumerate(sorted(sc["parts"], key=lambda x: int(x["n"]))):
            pdir = prod / "parts" / pt["key"]
            if not (pdir / "description.txt").exists():
                return None
            pd = parse_description((pdir / "description.txt").read_text(encoding="utf-8"))
            try:
                psc = load(pdir / "script.json")
            except (OSError, ValueError):
                psc = {}
            plast = pd["chapters"][-1][0] if pd.get("chapters") else 0
            items.append({"key": pt["key"], "n": int(pt["n"]), "youtube_id": PENDING_ID[:-1] + str(i),
                          "published_at": dt.datetime.now(TW).isoformat(timespec="minutes"),
                          "duration_s": max(float((psc.get("duration_est") or {}).get("seconds") or 0), plast + 30.0),
                          "yt_title": psc.get("title", pt.get("title", "")), "desc": pd})
        out = merge_parts(lid, items, len(items))
        out["preview"] = True
        return out
    if not desc.exists():
        return None
    d = parse_description(desc.read_text(encoding="utf-8"))
    last = d["chapters"][-1][0] if d.get("chapters") else 0
    dur = max(float((sc.get("duration_est") or {}).get("seconds") or 0), last + 30.0)
    return {"youtube_id": PENDING_ID, "published_at": dt.datetime.now(TW).isoformat(timespec="minutes"),
            "duration_s": dur, "yt_title": sc.get("title", ""), "desc": d, "preview": True}


# ---------------------------------------------------------------- 技能樹

def has_review(lid: str) -> bool:
    return (REPO / "lessons" / lid / "review" / "questions.json").is_file()


def tree_nodes(ctx: Ctx) -> list:
    """會長葉子的課：course.json 裡第一個有回顧題的課起；做好了卻沒有回顧題的（像 0-W）不算，還沒做的課也畫上葉子的位置。"""
    ids = [x["id"] for x in ctx.lessons]
    first = next((i for i, lid in enumerate(ids) if has_review(lid)), len(ids))
    return [x for x in ctx.lessons[first:]
            if x.get("level_no") is not None and (has_review(x["id"]) or not (REPO / "lessons" / x["id"]).is_dir())]


def tree_levels(nodes: list) -> list:
    levels = []
    for x in nodes:
        if not levels or levels[-1][0] != x["level_no"]:
            levels.append((x["level_no"], x["level"], []))
        levels[-1][2].append(x)
    return levels


def level_short(name: str) -> str:
    """「Lv1 上 看得懂（上）」→「Lv1 上」：樹上的藥丸只放短名，完整名稱在右邊的進度表。"""
    m = re.match(r"(Lv\d+(?: [上下])?)", name)
    return m.group(1) if m else name


# 葉子（區域座標，葉柄在原點、尖端朝 +x）；葉脈只在長出來的葉子上看得到
LEAF_D = "M0 0 C6 -9 19 -10 29 0 C19 10 6 9 0 0 Z"
VEIN_D = "M3 0 L23 0"
TREE_W, TREE_STEP = 560, 112


def _unit(x: float, y: float) -> tuple:
    L = math.hypot(x, y) or 1.0
    return x / L, y / L


def branch_shape(S, C, E, w0: float = 7.0, w1: float = 1.4) -> str:
    """枝：從主幹往外由粗變細。把二次曲線往兩側各推一段（起點推 w0、尾端推 w1）圍成一塊填色。"""
    t0 = _unit(C[0] - S[0], C[1] - S[1])
    t1 = _unit(E[0] - C[0], E[1] - C[1])
    n0, n1 = (-t0[1], t0[0]), (-t1[1], t1[0])
    nc = _unit(n0[0] + n1[0], n0[1] + n1[1])
    wc = (w0 + w1) / 2

    def pt(P, nn, w, sgn):
        return f"{P[0] + sgn * w * nn[0]:.1f} {P[1] + sgn * w * nn[1]:.1f}"
    return (f'<path class="wood" d="M{pt(S, n0, w0, 1)} Q{pt(C, nc, wc, 1)} {pt(E, n1, w1, 1)} '
            f'Q{E[0] + 2 * t1[0]:.1f} {E[1] + 2 * t1[1]:.1f} {pt(E, n1, w1, -1)} '
            f'Q{pt(C, nc, wc, -1)} {pt(S, n0, w0, -1)} Z"/>')


def leaf_pair(x: float, y: float, ang: float, spread: float = 24.0, scale: float = 1.0) -> str:
    out = []
    for slot, off in ((2, -spread), (5, spread)):
        tr = f"translate({x:.1f} {y:.1f}) rotate({ang + off:.1f})" + (f" scale({scale})" if scale != 1 else "")
        out.append(f'<g class="leaf s{slot}" transform="{tr}"><path d="{LEAF_D}"/><path class="vein" d="{VEIN_D}"/></g>')
    return "".join(out)


def tree_svg(nodes: list) -> str:
    """整門課的樹：一根主幹、每一級一根枝（左右交錯往上長，下面的枝長、上面的短），枝上每課一根小枝、兩片葉子
    （回顧題「2 課後」「5 課後」各一片）。每片葉子的位置都先畫成淡淡的葉形，長了沒有由 site.js 換 class：
    沒有紀錄時也是一棵完整的樹，長出來的上綠色（像著色本）。"""
    levels = tree_levels(nodes)
    n = len(levels)
    H = 150 + (n - 1) * TREE_STEP + 190
    cx, base = TREE_W / 2, H - 44
    top = base - 70 - (n - 1) * TREE_STEP - 96
    out = [f'<ellipse class="mound" cx="{cx}" cy="{base + 8}" rx="200" ry="24"/>',
           # 主幹：根部往兩邊張開、往上變細
           f'<path class="wood" d="M{cx - 34} {base + 6} C{cx - 18} {base - 4} {cx - 15} {base - 40} {cx - 14} {base - 80} '
           f'C{cx - 11} {base - 200} {cx - 5} {top + 120} {cx - 2.5} {top} L{cx + 2.5} {top} '
           f'C{cx + 5} {top + 120} {cx + 11} {base - 200} {cx + 14} {base - 80} '
           f'C{cx + 15} {base - 40} {cx + 18} {base - 4} {cx + 34} {base + 6} Z"/>',
           # 樹頂的新芽：還會往上長（下一級）
           f'<g class="sprout">{leaf_pair(cx, top + 2, -90, 34, 0.62)}</g>']
    for k, (no, name, items) in enumerate(levels):
        d = -1 if k % 2 == 0 else 1
        y = base - 70 - k * TREE_STEP
        dx = max(170, 236 - 14 * k)
        dy = dx * 0.42
        S, C, E = (cx, y), (cx + d * dx * 0.45, y - dy * 0.12), (cx + d * dx, y - dy)
        out.append(branch_shape(S, C, E))
        cnt = len(items)
        for i, x in enumerate(items):
            t = 0.24 + 0.74 * (i + 0.5) / cnt
            px = (1 - t) ** 2 * S[0] + 2 * (1 - t) * t * C[0] + t * t * E[0]
            py = (1 - t) ** 2 * S[1] + 2 * (1 - t) * t * C[1] + t * t * E[1]
            tx, ty = _unit(2 * (1 - t) * (C[0] - S[0]) + 2 * t * (E[0] - C[0]),
                           2 * (1 - t) * (C[1] - S[1]) + 2 * t * (E[1] - C[1]))
            nx, ny = d * ty, -d * tx          # 枝的法線，兩邊都朝上
            s = 1 if i % 2 == 0 else -1       # 小枝交錯長在枝的上面、下面
            vx, vy = _unit(s * nx + 0.55 * tx, s * ny + 0.55 * ty)
            twig = 9.0
            qx, qy = px + twig * vx, py + twig * vy
            ang = math.degrees(math.atan2(vy, vx))
            out.append(f'<g class="node" data-id="{e(x["id"])}" data-lv="{no}">'
                       f'<path class="twig" d="M{px:.1f} {py:.1f} L{qx:.1f} {qy:.1f}"/>'
                       f'{leaf_pair(qx, qy, ang)}<circle class="bud" cx="{qx:.1f}" cy="{qy:.1f}" r="4.2"/></g>')
        # 級別藥丸：在枝的尾端上方（短名；寬度照字數估）
        label = level_short(name)
        # 字 22（手機上縮成約 13 px 還讀得到）
        w = 26 + sum(22 if ord(ch) > 0x2E80 else 13 for ch in label)
        lx = min(max(E[0] - w / 2, 6), TREE_W - 6 - w)
        ly = E[1] - 58
        out.append(f'<g class="lv-pill"><rect x="{lx:.1f}" y="{ly:.1f}" width="{w:.1f}" height="36" rx="18"/>'
                   f'<text x="{lx + w / 2:.1f}" y="{ly + 25.5:.1f}" text-anchor="middle">{e(label)}</text></g>')
    return (f'<svg class="tree" id="tree" viewBox="0 0 {TREE_W} {H}" width="{TREE_W}" height="{H}" role="img" '
            f'aria-labelledby="tree-title"><title id="tree-title">技能樹：{n} 根枝、{len(nodes)} 課，每課兩片葉子。</title>'
            f'{"".join(out)}</svg>')


def leaf_icon(cls: str, label: str) -> str:
    """說明用的小圖：一根小枝兩片葉子，cls 是節點的狀態（空白、seen、pass、l2 l5）。"""
    bud = '<circle class="bud" cx="15" cy="27" r="4.2"/>'
    return (f'<svg viewBox="0 0 44 40" width="44" height="40" aria-hidden="true"><g class="node {cls}">'
            f'<path class="twig" d="M15 36 L15 27"/>{leaf_pair(15, 27, -90, 30, 0.9)}{bud}</g></svg>'
            f'<span>{e(label)}</span>')


def tree_page(ctx: Ctx) -> str:
    ctx.hand_chars = set()
    t = load(CONTENT / "tree.json")
    depth = 1
    nodes = tree_nodes(ctx)
    levels = tree_levels(nodes)
    total = 2 * len(nodes)
    meters = "".join(
        f'<li><span class="lv-name">{e(name)}</span><span class="meter" aria-hidden="true"><span data-lv-bar="{no}"></span></span>'
        f'<span class="lv-cnt" data-lv-cnt="{no}">0／{2 * len(items)} 片</span></li>' for no, name, items in levels)
    steps = "".join(f"<li>{leaf_icon(cls, '')}<p>{inline(s, ctx, depth)}</p></li>"
                    for cls, s in zip(("pass", "pass l2", "pass l2 l5"), t["how"]))
    legend = ('<ul class="tree-legend">'
              f'<li>{leaf_icon("", "還沒長")}</li><li>{leaf_icon("seen", "看完了")}</li>'
              f'<li>{leaf_icon("pass", "作業全對，等回顧題")}</li><li>{leaf_icon("pass l2 l5", "長出來了")}</li></ul>')
    lists = []
    for _no, name, items in levels:
        rows = []
        for x in items:
            href = ctx.href(x["id"], depth)
            title = (f'<a href="{e(href)}">{e(x["title"])}</a>' if href
                     else f'<span class="title-soon">{e(x["title"])}</span>')
            rows.append(f'<li data-id="{e(x["id"])}"><span class="num">{e(x["id"])}</span>'
                        f'<span class="body">{title}</span><span class="tree-state"></span></li>')
        lists.append(f'<h3>{e(name)}</h3><ol class="tree-list">{"".join(rows)}</ol>')
    body = f"""<div class="wrap tree-page">
<nav class="crumbs" aria-label="目前位置"><ol>
<li><a href="../">{e(ctx.cfg['course_name'])}</a></li>
<li aria-current="page">技能樹</li>
</ol></nav>
<h1>{e(t['h1'])}</h1>
<p class="lead">{inline(t['lead'], ctx, depth)}</p>
<div class="tree-layout">
<figure class="tree-fig">
{tree_svg(nodes)}
<figcaption>{legend}</figcaption>
</figure>
<section class="tree-side" aria-labelledby="h-mine">
<h2 id="h-mine">你的進度</h2>
<p class="tree-big" id="tree-summary" role="status"><strong id="tree-count">0</strong> 片葉子<span class="of">（全部 {total} 片）</span></p>
<p class="tree-note" id="tree-note">{inline(t['empty'], ctx, depth)}</p>
<ul class="tree-levels">{meters}</ul>
<h3 class="tree-get-h">怎麼看到你自己的樹</h3>
{term_panel("uv run check.py tree", "在課程資料夾打")}
<p>{inline(t['get'], ctx, depth)}</p>
<p class="sub-note">{inline(t['privacy'], ctx, depth)}</p>
<p class="tree-forget" hidden><button type="button" class="btn small" id="tree-forget">這台裝置不要記住我的樹</button></p>
</section>
</div>
<div class="article">
<section aria-labelledby="h-how">
<h2 id="h-how">葉子怎麼長出來</h2>
<ol class="tree-steps">{steps}</ol>
<p>{inline(t['how_why'], ctx, depth)}</p>
<p>{inline(t['watch_note'], ctx, depth)}</p>
</section>
<details class="tree-detail">
<summary>每一課的葉子（{len(nodes)} 課）</summary>
{"".join(lists)}
</details>
</div>
</div>"""
    o = org(ctx)
    ld = {"@context": "https://schema.org", "@graph": [
        o, {"@type": "WebPage", "name": t["seo_title"], "url": ctx.base + "tree/", "inLanguage": "zh-TW",
            "isPartOf": {"@id": ctx.base + "#website"}, "description": t["meta_description"]}]}
    return layout(ctx, title=t["seo_title"], description=t["meta_description"], canonical=ctx.base + "tree/",
                  body=body, depth=depth, og_image=ctx.base + "route_map.png", og_w=1600, og_h=1180, ld=ld)


def build(cfg: dict, write: bool = True, only: list = None) -> None:
    """write=False（python3 site/build.py check）：照樣跑完所有檢查、印字數，但不動 site/dist/。
    only：只檢查這幾課的課頁（check 1-3 1-4），其他課頁照樣當連結。"""
    course = load(REPO / "course.json")
    lessons = course_lessons(course, cfg)
    videos_file = CONTENT / "videos.json"
    videos = load(videos_file)["lessons"] if videos_file.exists() else {}
    pages = [p for p in cfg.get("pages", []) if (CONTENT / f"{p}.json").exists()]
    # 排程中的課（site.json 已經列了、影片還沒公開）：產生網站時先跳過，公開後 sync 就會出現；
    # check 時用製作稿的說明欄暫代影片資料（只有製作專案裡有），上架前就能檢查課頁
    for p in [p for p in pages if p not in videos]:
        pv = None if write else preview_video(p)
        if pv:
            videos[p] = pv
            print(f"{p}：影片還沒公開，用製作稿的說明欄暫代檢查（影片 ID 先用 {PENDING_ID}）")
        else:
            pages.remove(p)
            print(f"{p}：影片還沒公開，課頁先跳過（公開後跑 python3 site/build.py sync 再產生）")
    ctx = Ctx(cfg, lessons, videos, pages)
    if only:
        missing = [p for p in only if p not in pages]
        if missing:
            sys.exit(f"{'、'.join(missing)} 不在 site.json 的 pages，或還沒有 content/<課號>.json")
        pages = [p for p in pages if p in only]

    files = {"index.html": home_page(ctx)}
    for lid in pages:
        files[f"{lid}/index.html"] = lesson_page(ctx, lid)
    files["tree/index.html"] = tree_page(ctx)
    check_answers(ctx, pages, files)
    report_length(pages, files)
    home_updated = load(CONTENT / "home.json")["updated"]
    urls = [(ctx.base, home_updated)] + [(f"{ctx.base}{lid}/", load(CONTENT / f"{lid}.json")["updated"])
                                         for lid in pages]
    urls.append((f"{ctx.base}tree/", load(CONTENT / "tree.json")["updated"]))
    files["sitemap.xml"] = ('<?xml version="1.0" encoding="UTF-8"?>\n'
                            '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
                            + "".join(f" <url><loc>{e(u)}</loc><lastmod>{m}</lastmod></url>\n" for u, m in urls)
                            + "</urlset>\n")
    files["robots.txt"] = f"User-agent: *\nAllow: /\n\nSitemap: {ctx.base}sitemap.xml\n"
    files[".nojekyll"] = ""
    files["style.css"] = (SITE / "style.css").read_text(encoding="utf-8")
    files["site.js"] = (SITE / "site.js").read_text(encoding="utf-8")
    for name, text in files.items():
        check_text(name, text)
    if not write:
        print(f"檢查完成（沒有寫入 site/dist/）：首頁＋{len(pages)} 個課頁")
        return
    # 檢查都過了才動 dist。不整個刪掉 dist（本機預覽的伺服器會跟著 404），只清掉裡面的東西再重寫
    DIST.mkdir(parents=True, exist_ok=True)
    for old in DIST.iterdir():
        if old.is_dir():
            shutil.rmtree(old)
        else:
            old.unlink()
    for name, text in files.items():
        out = DIST / name
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(text, encoding="utf-8")
    shutil.copyfile(REPO / "docs" / "route_map.png", DIST / "route_map.png")
    (DIST / "assets").mkdir(exist_ok=True)
    for name in MASCOTS:
        shutil.copyfile(SITE / "assets" / f"{name}.webp", DIST / "assets" / f"{name}.webp")
    # site/root/ 裡的檔原樣放到網站根目錄（Google Search Console 的驗證檔 google*.html；驗證後也不能刪）
    for f in sorted((SITE / "root").glob("*")) if (SITE / "root").is_dir() else []:
        if f.is_file():
            shutil.copyfile(f, DIST / f.name)
    print(f"完成：site/dist/（首頁＋{len(pages)} 個課頁：{'、'.join(pages) or '無'}）")


def main(argv) -> None:
    cfg = load(CONTENT / "site.json")
    if argv[1:2] == ["sync"]:
        sync(cfg)
    elif argv[1:2] == ["check"]:
        build(cfg, write=False, only=argv[2:])
        return
    elif argv[1:]:
        sys.exit(__doc__)
    build(cfg)


if __name__ == "__main__":
    main(sys.argv)
