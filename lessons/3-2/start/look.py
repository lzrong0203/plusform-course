"""看 my-ledger（第三級一路要改的帳本）現在的樣子。

它讀的是作業本以外的資料夾：~/code/my-ledger。只讀那一個資料夾，不改裡面的檔，也不連網。
在作業本資料夾打：uv run lessons/3-2/look.py
check 也是跑這一支，看它印出來的字。這是課程準備的，不用改。
my-ledger 放在別的地方：先設環境變數 MY_LEDGER 再跑。
"""

import importlib.util
import os
import shutil
import subprocess
import sys
import tempfile
from collections.abc import Callable
from pathlib import Path

# ===== 共用的部分：3-2 以後整段照抄 =====


def find_folder() -> Path:
    """先看環境變數 MY_LEDGER；沒設，就是作業本隔壁的 my-ledger（~/code/my-ledger）。"""
    if os.environ.get("MY_LEDGER"):
        return Path(os.environ["MY_LEDGER"]).expanduser().resolve()
    beside = Path(__file__).resolve().parents[2].parent / "my-ledger"
    return beside if beside.is_dir() else Path.home() / "code" / "my-ledger"


def short(path: Path) -> str:
    """家目錄印成 ~，跟你在終端機打的一樣。"""
    try:
        return "~/" + path.resolve().relative_to(Path.home().resolve()).as_posix()
    except ValueError:
        return path.as_posix()


def git(repo: Path, *args: str) -> subprocess.CompletedProcess[str]:
    """在 repo 裡打一個 git 指令。GIT_OPTIONAL_LOCKS=0：連 git 自己的小紀錄都不更新。"""
    env = dict(os.environ, GIT_OPTIONAL_LOCKS="0", GIT_TERMINAL_PROMPT="0", LC_ALL="C")
    for name in ("GIT_DIR", "GIT_WORK_TREE", "GIT_INDEX_FILE", "GIT_PREFIX"):
        env.pop(name, None)
    return subprocess.run(
        ["git", "-c", "core.quotepath=false", *args],
        cwd=repo,
        env=env,
        check=False,
        stdin=subprocess.DEVNULL,
        capture_output=True,
        encoding="utf-8",
        errors="replace",
        timeout=30,
    )


def say(name: str, ok: bool, detail: str, todo: str = "") -> bool:
    """印一項。check 找的是「[對] 名稱」，所以名稱定了就不要改。"""
    print(f"[{'對' if ok else '還沒'}] {name}：{detail}")
    if not ok:
        for line in todo.splitlines():
            print(f"    下一步：{line}")
    return ok


def ready() -> Path | None:
    """資料夾、git、存檔點三項都有，才交回 my-ledger 的位置；少一項就印下一步，交回 None。"""
    repo = find_folder()
    print(f"只讀 {short(repo)} 這個資料夾，不改裡面的檔，也不連網")
    if not repo.is_dir():
        todo = "照這課的 README，先把 my-ledger 做出來"
        say("資料夾", False, f"找不到 {short(repo)}", todo)
        return None
    say("資料夾", True, "找到了")
    if shutil.which("git") is None:
        todo = "關掉終端機、重開一次；還是沒有，回 0-7 看怎麼裝"
        say("git", False, "找不到 git 這個指令", todo)
        return None
    top = git(repo, "rev-parse", "--show-toplevel")
    start = f"cd {short(repo)}\ngit init -b main"
    if "dubious ownership" in top.stderr:
        trust = f'git config --global --add safe.directory "{repo.as_posix()}"'
        todo = f"先確認 {short(repo)} 是不是你自己建的\n不是：不要信任它，自己從頭建一個"
        todo += f"\n是：再打 {trust}"
        say("git", False, "這個資料夾是別的使用者建的，git 不肯讀", todo)
        return None
    if top.returncode != 0:
        say("git", False, "這個資料夾還沒有 git 的紀錄", start)
        return None
    outside = Path(top.stdout.strip())
    if not outside.samefile(repo):
        detail = f"它現在算在外面那個資料夾 {short(outside)} 的紀錄裡"
        say("git", False, detail, start)
        return None
    say("git", True, "有自己的紀錄")
    if not commits(repo):
        say("存檔點", False, "一個都還沒有", "git add 挑檔案，再 git commit")
        return None
    return repo


def commits(repo: Path, where: str = "HEAD") -> list[tuple[str, str]]:
    """存檔點，新的在前面：[(代號, 說明), …]。where 可以換成分支的名字，或 --all。"""
    r = git(repo, "log", "--format=%h%x09%s", where, "--")
    if r.returncode != 0:
        return []
    rows = [line.split("\t", 1) for line in r.stdout.splitlines()]
    return [(row[0], row[1]) for row in rows]


def saved_files(repo: Path, where: str = "HEAD") -> list[str]:
    """一個存檔點裡有哪些檔（預設看最新的那一個）。"""
    out = git(repo, "ls-tree", "-r", "-z", "--name-only", where).stdout
    return [name for name in out.split("\0") if name]


def ever_saved(repo: Path) -> set[str]:
    """所有存檔點裡出現過的檔，後來刪掉的也算。"""
    out = git(repo, "log", "--all", "-m", "--format=", "--name-only", "-z").stdout
    found = [name.strip("\n") for name in out.split("\0")]
    return {name for name in found if name}


def saved_text(repo: Path, name: str, where: str = "HEAD") -> str:
    """存檔點裡那個檔的內容；沒有這個檔就交回空字串。換行一律當成 \\n。"""
    r = git(repo, "show", f"{where}:{name}")
    return r.stdout.replace("\r\n", "\n") if r.returncode == 0 else ""


def unsaved(repo: Path) -> list[str]:
    """改了或新的、還沒存進存檔點的檔。被 .gitignore 擋住的不算。"""
    out = git(repo, "status", "--porcelain", "-z", "--no-renames", "-uall").stdout
    return [item[3:] for item in out.split("\0") if item]


def ignored(repo: Path, name: str) -> bool:
    """my-ledger 自己的 .gitignore 有沒有擋住這個檔名（檔案不用真的存在）。"""
    path = name + "x" if name.endswith("/") else name  # 資料夾：看裡面的檔擋不擋得住
    out = git(repo, "check-ignore", "-v", "--no-index", "--", path).stdout
    return out.startswith(".gitignore:") and ":!" not in out.split("\t")[0]


def names(items: list[str], most: int = 4) -> str:
    """檔名太多就只印前幾個。"""
    more = f" 等 {len(items)} 個" if len(items) > most else ""
    return "、".join(items[:most]) + more


def see_saved(repo: Path) -> None:
    """「存好了」這一項：每一課都用得到。"""
    left = unsaved(repo)
    detail = f"{names(left)} 還沒進存檔點" if left else "改過的都進存檔點了"
    todo = "git status 看是哪些，要的用 git add 挑進去，再 git commit"
    say("存好了", not left, detail, todo)


def run(main: Callable[[], None]) -> None:
    """跑這一課的 main；git 卡住或檔案打不開時，也用一句話講清楚。"""
    sys.stdout.reconfigure(errors="replace")
    try:
        main()
    except (OSError, subprocess.SubprocessError) as error:
        todo = "再跑一次；還是這樣，把上面這一行貼到影片留言"
        say("look.py", False, f"沒有跑完：{error}", todo)


# ===== 3-2 自己的部分 =====

LESSON = Path(__file__).resolve().parent  # 作業本的 lessons/3-2/
ROWS = """日期,分類,金額
2025-11-08,餐飲,390
2025-11-22,居家,800
2026-11-01,餐飲,455
2026-11-02,交通,500
2026-11-09,娛樂,320
"""
# 作業本的環境沒有 pytest 時用的：一個一個呼叫 test_ 開頭的函式
ONE_BY_ONE = """import sys
import tempfile
from pathlib import Path
sys.path.insert(0, "tests")
import test_report
for name in dir(test_report):
    if name.startswith("test_"):
        getattr(test_report, name)(Path(tempfile.mkdtemp(dir=".")))
"""


def copy_out(tmp: Path, program: str, tests: str = "") -> None:
    """把程式和測試抄到暫存資料夾，在那裡跑；my-ledger 裡的檔和帳都不碰。"""
    (tmp / "tests").mkdir(exist_ok=True)
    (tmp / "ledger.py").write_text(program, encoding="utf-8")
    (tmp / "entries.csv").write_text(ROWS, encoding="utf-8")
    (tmp / "tests" / "test_report.py").write_text(tests, encoding="utf-8")


def python(tmp: Path, *args: str) -> subprocess.CompletedProcess[str]:
    """在暫存資料夾跑一次 Python。"""
    return subprocess.run(
        [sys.executable, "-B", *args],
        cwd=tmp,
        env=dict(os.environ, PYTHONIOENCODING="utf-8", PYTHONUTF8="1"),
        check=False,
        stdin=subprocess.DEVNULL,
        capture_output=True,
        encoding="utf-8",
        errors="replace",
        timeout=30,
    )


def november(program: str) -> list[str]:
    """用五筆小帳跑 report --month 2026-11，交回印出來的每一行；當掉就交回空的。"""
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as folder:
        tmp = Path(folder)
        copy_out(tmp, program)
        r = python(tmp, "ledger.py", "report", "--month", "2026-11")
        return r.stdout.splitlines() if r.returncode == 0 else []


def tests_pass(program: str, tests: str) -> bool:
    """這份 test_report.py 在這份程式上，是不是全部都過。"""
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as folder:
        tmp = Path(folder)
        copy_out(tmp, program, tests)
        args = ["-c", ONE_BY_ONE]
        if importlib.util.find_spec("pytest"):
            args = ["-m", "pytest", "-q", "-p", "no:cacheprovider"]
        return python(tmp, *args).returncode == 0


def merges(repo: Path, *where: str) -> list[str]:
    """哪幾個存檔點是合併出來的（有兩個上一個）。"""
    return git(repo, "rev-list", "--merges", *where, "--").stdout.split()


def has_year(lines: list[str]) -> bool:
    """只算 2026 年的：沒有 2025 年那筆居家，合計那一行寫得出是哪個月、多少錢。"""
    last = lines[-1] if lines else ""
    return "居家" not in "".join(lines) and "2026-11" in last and "1275" in last


def has_percent(lines: list[str]) -> bool:
    """每一類後面都寫了占多少。"""
    want = {"餐飲": "36%", "交通": "39%", "娛樂": "25%"}
    return all(any(k in x and v in x for x in lines) for k, v in want.items())


def see_program(program: str) -> None:
    """main 最新的存檔點：年份修好了嗎、兩邊的功能都在嗎。"""
    lines = november(program)
    todo = "開 fix-year 分支，讓 report 年和月一起比、合計前面寫年月，再合回 main"
    detail = "report --month 2026-11 只算 2026 年的" if has_year(lines) else "還沒有只算 2026 年的"
    say("年份", has_year(lines), detail, todo)
    if "<<<<<<<" in program or ">>>>>>>" in program:
        todo = "打開 ledger.py，把三行記號刪掉，留下要的那幾行，再存一次"
        say("兩邊都在", False, "衝突的記號還留在存檔點裡", todo)
        return
    both = has_year(lines) and has_percent(lines)
    detail = "年月和占比都印得出來" if both else "年月和占比，還沒有同時印出來"
    todo = "打 uv run ledger.py report --month 2026-11，看少了哪一樣"
    say("兩邊都在", both, detail, todo)


def see_tests(program: str, tests: str) -> None:
    """你的測試：在你的程式上要全過；占比不見了、占比算錯了，都要會紅。"""
    todo = "把 test_report.py 複製進 my-ledger 的 tests/，照 README 補占比的測試"
    if not tests:
        say("占比的測試", False, "存檔點裡沒有 tests/test_report.py", todo)
        return
    gone = (LESSON / "wrong_merge.py").read_text(encoding="utf-8")
    fixed = 'print(category, total, "100%")'
    wrong = gone.replace("print(category, total)", fixed)
    if not tests_pass(program, tests):
        todo = "打 uv run pytest，看紅的是哪一個，再想是程式錯了，還是測試舊了"
        say("占比的測試", False, "在你自己的程式上就有紅的", todo)
    elif tests_pass(gone, tests):
        say("占比的測試", False, "占比不見了，你的測試照樣全過", todo)
    elif tests_pass(wrong, tests):
        todo = "再補一個有兩類的測試，像 README 的 test_percent"
        say("占比的測試", False, "每一類都寫 100%，你的測試照樣全過", todo)
    else:
        say("占比的測試", True, "占比不見了、算錯了，都會紅")


def main() -> None:
    repo = ready()
    if repo is None:
        return
    if not commits(repo, "main"):
        todo = "git branch -m main（把現在這條分支改名叫 main）"
        say("main", False, "找不到叫 main 的分支", todo)
        return
    program = saved_text(repo, "ledger.py", "main")
    see_program(program)

    found = merges(repo, "main")
    detail = "main 裡看得到一次合併" if found else "main 裡還沒有合併過的存檔點"
    todo = "照第二圈，在 main 打 git merge percent，解完衝突再存"
    say("合併", bool(found), detail, todo)
    see_tests(program, saved_text(repo, "tests/test_report.py", "main"))

    try_out = merges(repo, "ai-merge", "^main")
    detail = "在 ai-merge 分支，main 沒有動到" if try_out else "還沒有 ai-merge 分支"
    todo = "照第三圈，git switch -c ai-merge fix-year，再合併一次"
    say("AI 的合併", bool(try_out), detail, todo)
    see_saved(repo)


if __name__ == "__main__":
    run(main)
