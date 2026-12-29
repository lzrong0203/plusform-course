"""看 my-ledger（第三級一路要改的帳本）現在的樣子。

它讀的是作業本以外的資料夾：~/code/my-ledger。只讀那一個資料夾，不改裡面的檔，也不連網。
在作業本資料夾打：uv run lessons/3-1/look.py
check 也是跑這一支，看它印出來的字。這是課程準備的，不用改。
my-ledger 放在別的地方：先設環境變數 MY_LEDGER 再跑。
"""

import os
import shutil
import subprocess
import sys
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


# ===== 3-1 自己的部分 =====

NEEDED = [
    ".gitignore",
    "ledger.py",
    "pyproject.toml",
    "tests/test_cli.py",
    "tests/test_export.py",
    "tests/test_last.py",
    "uv.lock",
]
PRIVATE = ["entries.csv", "report-2026-11.csv", ".venv/", "__pycache__/"]


def is_private(name: str) -> bool:
    """帳、月報（.csv）、裝出來的東西：不該出現在任何一個存檔點裡。sample 開頭的是範例，可以。"""
    last = name.split("/")[-1]
    data = last.endswith(".csv") and not last.startswith("sample")
    return data or ".venv/" in name or "__pycache__/" in name


def main() -> None:
    repo = ready()
    if repo is None:
        return
    count = len(commits(repo))
    todo = "改完一件事，就 git add、git commit 再存一個"
    say("存檔點", count >= 2, f"有 {count} 個", todo)

    loose = [name for name in PRIVATE if not ignored(repo, name)]
    detail = f".gitignore 還沒擋住 {names(loose)}" if loose else "帳和月報都擋住了"
    todo = "打開 my-ledger 的 .gitignore，照 README 補那幾行"
    say("擋住的檔", not loose, detail, todo)

    leaked = sorted(name for name in ever_saved(repo) if is_private(name))
    detail = f"{names(leaked)} 進過存檔點" if leaked else "每一個存檔點裡都沒有帳"
    todo = "照 README 的「帳存進去了怎麼辦」，重做一份紀錄"
    say("帳沒進去", not leaked, detail, todo)

    inside = saved_files(repo)
    missing = [name for name in NEEDED if name not in inside]
    detail = f"最新的存檔點裡沒有 {names(missing)}" if missing else "程式和測試都在"
    todo = "git add 加檔名挑進去，再 git commit"
    say("該存的檔", not missing, detail, todo)

    found = "def test_first_add" in saved_text(repo, "tests/test_cli.py")
    detail = "test_first_add 存進去了" if found else "存檔點裡還沒有 test_first_add"
    todo = "補在 tests/test_cli.py 最下面，git add、git commit"
    say("新的測試", found, detail, todo)

    see_saved(repo)


if __name__ == "__main__":
    run(main)
