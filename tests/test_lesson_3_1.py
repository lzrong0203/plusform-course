"""3-1〈Git 在做什麼：從存檔按鈕到指令〉：作業與 check 的回歸測試（每課自己一個測試檔，不改 test_regressions.py）。

沒有新加 grader 欄位：answers（find、stage、notes）、run（look.py、look_tests.py 只讀 my-ledger）、filled（message.md）。
  - 熊的紀錄（bear_history.txt）在三種 git 設定下讀回來，代號都一樣；2,465、1,275 用那時候的 ledger.py 真的匯出來。
  - look.py：找不到資料夾、不是 git、算在外面的資料夾、沒有存檔點、帳進去了、有東西沒存、做完；一律不噴 Traceback、不動 .git。
  - stage.txt 的三題用真的 git 跑一次。
  - 3-1 全過以後跳出 2-11 的回顧題，不同天答對才長葉子。
全部不連網。pytest 用 uv add --offline 從快取裝；快取裡沒有就跳過要用它的測試。
全部寫在 PLUSFORM_TEST_WS 底下。需要 uv 和 git。
"""

from __future__ import annotations

import json
import os
import shutil
import subprocess
import sys
import unittest

from _support import COURSE, UV, WS, fresh_dir, git, make_env, run_check, uv_ledger

from engine import grader  # noqa: E402

BASE = WS / "l301"
L = BASE / "code" / "ledger"
LID = "3-1"
D = COURSE / "lessons" / LID
MINE = BASE / "my-ledger 我的"   # 路徑有空白和中文
PIN = "2026-11-20T00:00:00Z"
_SKIP: dict[str, str] = {}


def read(rel: str) -> str:
    return (D / rel).read_text(encoding="utf-8")


def start():
    dest = L / "lessons" / LID
    if dest.exists():
        shutil.rmtree(dest)
    shutil.copytree(D / "start", dest)
    return dest


def ev(ids: list[str]) -> list[grader.Result]:
    les = grader.load_lesson(LID, COURSE)
    return grader.evaluate(les, L, only=[c for c in les.checks if c["id"] in ids]).results


LOOKS = ["ignore", "private", "needed", "newtest", "two", "clean"]


def oks() -> dict[str, bool]:
    return {r.id: r.ok for r in ev(LOOKS)}


def look() -> str:
    env = dict(grader.child_env(), MY_LEDGER=str(MINE))
    r = subprocess.run([sys.executable, "-B", str(D / "start/look.py")], env=env, capture_output=True, encoding="utf-8")
    assert r.returncode == 0 and "Traceback" not in r.stdout + r.stderr, r.stdout + r.stderr
    return r.stdout


def copy_done():
    """S1 的檔，加上從作業本複製過來的帳（不進存檔點）。"""
    if MINE.exists():
        shutil.rmtree(MINE)
    shutil.copytree(D / "reference/my-ledger", MINE)
    shutil.copyfile(D / "start/v2/entries.csv", MINE / "entries.csv")


def done():
    copy_done()
    git(MINE, "init", "-q", "-b", "main")
    full = (MINE / "tests/test_cli.py").read_text(encoding="utf-8")
    (MINE / "tests/test_cli.py").write_text(full.split("\n\n\ndef test_first_add")[0] + "\n", encoding="utf-8")
    git(MINE, "add", ".gitignore", "ledger.py", "pyproject.toml", "uv.lock", "tests")
    git(MINE, "commit", "-q", "-m", "帳本搬成自己的專案，帳不放進來")
    (MINE / "tests/test_cli.py").write_text(full, encoding="utf-8")
    git(MINE, "add", "tests/test_cli.py")
    git(MINE, "commit", "-q", "-m", "補一個測試")


def setUpModule():
    if UV is None or shutil.which("git") is None:
        raise unittest.SkipTest("需要 uv 和 git")
    fresh_dir("l301")
    os.environ["GIT_CONFIG_GLOBAL"] = os.devnull
    os.environ["GIT_CONFIG_NOSYSTEM"] = "1"
    os.environ["MY_LEDGER"] = str(MINE)
    uv_ledger(L)
    full = [UV, "add", "--dev", "pytest", "--offline", "--quiet"]
    for extra in ([], ["--exclude-newer", PIN]):
        r = subprocess.run([*full, *extra], cwd=L, env=grader.child_env(), capture_output=True, text=True)
        if r.returncode == 0:
            break
    else:
        _SKIP["pytest"] = "uv 的快取裡沒有 pytest（測試不連網）：" + r.stderr.strip()[-200:]
        print("\n[test_lesson_3_1] SKIP " + _SKIP["pytest"], file=sys.stderr)
    start()


def tearDownModule():
    for k in ("GIT_CONFIG_GLOBAL", "GIT_CONFIG_NOSYSTEM", "MY_LEDGER"):
        os.environ.pop(k, None)


class Basics(unittest.TestCase):
    def test_lesson_is_listed_right_after_2_12(self):
        order = grader.course_order(grader.course_info(COURSE))
        self.assertEqual(order[order.index("3-1") - 2:order.index("3-1") + 1], ["2-11", "2-12", "3-1"])
        self.assertIn("3-1", grader.available_lessons(COURSE))

    def test_v2_is_the_2_12_ledger(self):
        """沒做完 2-12 的人從 start/v2 接：ledger.py 和 3-1 做完的那一份一字不差（這一課不改程式）。"""
        self.assertEqual(read("start/v2/ledger.py"), read("reference/my-ledger/ledger.py"))

    def test_first_add_text_is_the_reference_test(self):
        want = read("reference/my-ledger/tests/test_cli.py").split("\n\n\ndef test_first_add")[1]
        got = read("start/first_add.txt").split("def test_first_add")[1]
        strip = [ln for ln in want.splitlines() if not ln.strip().startswith("#")]
        self.assertEqual(got.splitlines(), strip)

    def test_readme_ignore_lines(self):
        block = "\n".join("   " + ln for ln in read("reference/my-ledger/.gitignore").splitlines())
        self.assertIn(block, read("README.md"))


class Bear(unittest.TestCase):
    HEAD = "2c5ce290a6055e36a0e64d8c21ed09f8c6d1f092"

    def make(self, name: str, config: str = "", crlf: bool = False, **more: str):
        top = BASE / name
        if top.exists():
            shutil.rmtree(top)
        here = top / "code/ledger/lessons/3-1"
        here.mkdir(parents=True)
        for f in ("make_bear.py", "bear_history.txt"):
            data = (D / "start" / f).read_bytes()
            (here / f).write_bytes(data.replace(b"\n", b"\r\n") if crlf else data)
        cfg = top / "gitconfig"
        cfg.write_text(config, encoding="utf-8")
        env = dict(grader.child_env(), GIT_CONFIG_GLOBAL=str(cfg), **more)
        r = subprocess.run([sys.executable, "-B", "lessons/3-1/make_bear.py"], cwd=top / "code/ledger", env=env, capture_output=True, encoding="utf-8")
        self.assertEqual(r.returncode, 0, r.stderr)
        return top / "code/bear-ledger", r.stdout

    def g(self, repo, *args: str) -> str:
        return git(repo, *args).stdout.strip()

    def test_same_ids_on_every_computer(self):
        windows = "[core]\n\tautocrlf = true\n[commit]\n\tgpgsign = true\n[init]\n\tdefaultBranch = master\n\tdefaultObjectFormat = sha256\n"
        for name, kw in (("plain", {}), ("windows", {"config": windows, "crlf": True}), ("sha256", {"GIT_DEFAULT_HASH": "sha256"})):
            repo, _ = self.make(name, **kw)
            self.assertEqual(self.g(repo, "rev-parse", "HEAD"), self.HEAD)
            self.assertEqual(self.g(repo, "status", "--porcelain"), "")

    def test_does_not_touch_an_existing_folder(self):
        repo, _ = self.make("again")
        (repo / "ledger.py").write_text("我改過的\n", encoding="utf-8")
        env = grader.child_env()
        r = subprocess.run([sys.executable, "-B", "lessons/3-1/make_bear.py"], cwd=repo.parent / "ledger", env=env, capture_output=True, encoding="utf-8")
        self.assertIn("沒有動它", r.stdout)
        self.assertEqual((repo / "ledger.py").read_text(encoding="utf-8"), "我改過的\n")

    def test_the_answers(self):
        """find.txt 四題，用 README 教的指令真的查得到。"""
        repo, _ = self.make("answers")
        touched = self.g(repo, "log", "--oneline", "--", "ledger.py").splitlines()
        self.assertEqual([x[:7] for x in touched], ["76dea58", "d96f78b", "e37f8ed"])
        self.assertEqual(self.g(repo, "log", "--oneline", "--", "11月月報.csv"), "7f2bbdf 記帳")
        self.assertEqual(self.g(repo, "diff", "d96f78b", "7f2bbdf", "--", "ledger.py"), "")
        self.assertIn("+2025-11-08,餐飲,390", self.g(repo, "diff", "d96f78b", "7f2bbdf", "--", "entries.csv"))
        fix = self.g(repo, "diff", "d96f78b", "76dea58", "--", "ledger.py")
        self.assertIn('-        if int(row["日期"][5:7]) == month:', fix)
        self.assertIn('+        if row["日期"][:7] == year_month:  # 年和月都要一樣', fix)
        self.assertEqual(self.g(repo, "log", "--oneline", "--", "需求單.md"), "bdc87bb 交辦前")
        questions = json.loads(read("answers/find.json"))["questions"]
        self.assertEqual([q["accept"][0] for q in questions], ["3", "0", "bdc87bb", "B"])
        self.assertIn(self.g(repo, "rev-parse", "bdc87bb"), questions[2]["accept"])   # 7 個字、完整的 40 個字都算對
        self.assertNotIn("bdc87bb", read("README.md"))   # 第 3 題 README 不講答案
        self.assertNotIn("76dea58 -- ledger.py", read("README.md"))   # 第 4 步要自己挑兩個代號
        for given, ok in (("bdc87bb", True), ("BDC87BB", True), ("bdc87bb6", True), (self.g(repo, "rev-parse", "bdc87bb"), True), ("bdc87bb 交辦前", True), ("3a49668", False), ("bdc87", False)):
            text = read("start/find.txt").split("\n答：")
            (L / "lessons" / LID / "find.txt").write_text(text[0] + "\n答：3" + text[1] + "\n答：0" + text[2] + "\n答：" + given + text[3] + "\n答：B" + text[4], encoding="utf-8")
            self.assertEqual([r.ok for r in ev(["find_q"])], [True, True, ok, True], given)
        start()

    def test_the_two_reports_are_real(self):
        """2,465 和 1,275：用那兩個存檔點的 ledger.py 再匯出一次，跟紀錄裡的檔一樣。"""
        repo, _ = self.make("reports")
        for commit, name, args, total in (("7f2bbdf", "11月月報.csv", ["--month", "11", "-o", "11月月報.csv"], "2465"),
                                          ("76dea58", "report-2026-11.csv", ["2026-11"], "1275")):
            git(repo, "checkout", "-q", commit)
            before = (repo / name).read_bytes()
            (repo / name).unlink()
            subprocess.run([sys.executable, "-B", "ledger.py", "export", *args], cwd=repo, env=grader.child_env(), check=True, capture_output=True)
            after = (repo / name).read_bytes().replace(b"\r\n", b"\n")
            self.assertEqual(after, before)
            self.assertTrue(after.decode("utf-8").rstrip().endswith("," + total))
            git(repo, "reset", "-q", "--hard")

    def test_ids_in_the_text(self):
        for rel in ("README.md", "start/find.txt"):
            self.assertIn("7f2bbdf", read(rel))
            self.assertIn("d96f78b", read(rel))


class Look(unittest.TestCase):
    def test_no_folder(self):
        if MINE.exists():
            shutil.rmtree(MINE)
        out = look()
        self.assertIn("這個資料夾，不改裡面的檔，也不連網", out.splitlines()[0])
        self.assertIn("[還沒] 資料夾：找不到", out)
        self.assertEqual(set(oks().values()), {False})

    def test_not_git_then_no_commit(self):
        copy_done()
        self.assertIn("[還沒] git：這個資料夾還沒有 git 的紀錄", look())
        git(MINE, "init", "-q", "-b", "main")
        self.assertIn("[還沒] 存檔點：一個都還沒有", look())

    def test_inside_another_repo(self):
        copy_done()
        git(BASE, "init", "-q", "-b", "main")
        try:
            self.assertIn("它現在算在外面那個資料夾", look())
        finally:
            shutil.rmtree(BASE / ".git")

    def test_ledger_data_saved_by_mistake_stays_red(self):
        copy_done()
        (MINE / ".gitignore").unlink()
        git(MINE, "init", "-q", "-b", "main")
        git(MINE, "add", "-A")
        git(MINE, "commit", "-q", "-m", "全部")
        shutil.copyfile(D / "reference/my-ledger/.gitignore", MINE / ".gitignore")
        git(MINE, "rm", "-q", "--cached", "entries.csv")
        git(MINE, "add", ".gitignore")
        git(MINE, "commit", "-q", "-m", "補上")
        self.assertIn("[還沒] 帳沒進去：entries.csv 進過存檔點", look())   # 後來拿掉也一樣：舊的存檔點裡還有
        self.assertFalse(oks()["private"])
        self.assertTrue(oks()["ignore"])

    def test_any_csv_is_private_except_sample(self):
        """換了檔名的帳（備份、中文檔名的月報）也抓得到；sample 開頭的範例可以放。"""
        for name, ok in (("11月月報.csv", False), ("entries備份.csv", False), ("sample.csv", True)):
            done()
            (MINE / name).write_text("日期,分類,金額\n", encoding="utf-8")
            git(MINE, "add", "-f", name)
            git(MINE, "commit", "-q", "-m", "放進去")
            self.assertEqual(oks()["private"], ok, name)

    def test_both_ways_of_writing_gitignore_pass(self):
        """影片先寫的四行（entries.csv、report-*.csv）和最後的 *.csv，look.py 都認得。"""
        for lines in ("*.csv\n.venv/\n__pycache__/\n", "entries.csv\nreport-*.csv\n.venv/\n__pycache__/\n"):
            done()
            (MINE / ".gitignore").write_text(lines, encoding="utf-8")
            self.assertTrue(oks()["ignore"], lines)

    def test_unsaved(self):
        done()
        (MINE / "tests/test_cli.py").write_text((MINE / "tests/test_cli.py").read_text(encoding="utf-8") + "# 改了\n", encoding="utf-8")
        (MINE / "草稿 一.txt").write_text("x", encoding="utf-8")
        out = look()
        self.assertIn("[還沒] 存好了：tests/test_cli.py、草稿 一.txt 還沒進存檔點", out)

    def test_done_and_reads_only(self):
        done()
        before = {p: p.read_bytes() for p in (MINE / ".git").rglob("*") if p.is_file()}
        self.assertEqual(set(oks().values()), {True}, look())
        self.assertEqual(before, {p: p.read_bytes() for p in (MINE / ".git").rglob("*") if p.is_file()})

    def test_saved_tests_run_from_the_commit(self):
        if "pytest" in _SKIP:
            self.skipTest(_SKIP["pytest"])
        done()
        (MINE / "ledger.py").write_text("資料夾裡弄壞了，還沒存\n", encoding="utf-8")
        r = ev(["tests"])[0]
        self.assertTrue(r.ok, r.detail)   # 看的是存檔點裡的那一份
        done()
        text = (MINE / "ledger.py").read_text(encoding="utf-8")
        a = text.index("        if is_new:")
        (MINE / "ledger.py").write_text(text[:a] + text[text.index("        writer.writerow([today", a):], encoding="utf-8")
        git(MINE, "commit", "-q", "-am", "弄壞")
        r = ev(["tests"])[0]
        self.assertFalse(r.ok)
        self.assertIn("test_first_add", r.detail)


class Stage(unittest.TestCase):
    def test_three_answers_with_real_git(self):
        repo = fresh_dir("l301/stage")
        git(repo, "init", "-q", "-b", "main")
        f = repo / "a.txt"
        f.write_text("一\n", encoding="utf-8")
        git(repo, "add", "a.txt")
        git(repo, "commit", "-q", "-m", "1")
        f.write_text("一\n二\n", encoding="utf-8")
        git(repo, "add", "a.txt")
        f.write_text("一\n二\n三\n", encoding="utf-8")
        git(repo, "restore", "a.txt")
        self.assertEqual(f.read_text(encoding="utf-8"), "一\n二\n")          # 第 2 題：回到 add 那一刻
        f.write_text("一\n二\n三\n", encoding="utf-8")
        git(repo, "commit", "-q", "-m", "2")
        self.assertEqual(git(repo, "show", "HEAD:a.txt").stdout, "一\n二\n")   # 第 1 題：存進去的是 add 那一刻
        (repo / ".gitignore").write_text("a.txt\n", encoding="utf-8")
        self.assertIn(" M a.txt", git(repo, "status", "--porcelain").stdout)   # 第 3 題：存過的檔，.gitignore 管不到
        key = [q["accept"][0] for q in json.loads(read("answers/stage.json"))["questions"]]
        self.assertEqual(key, ["C", "A", "B"])


class Leaf(unittest.TestCase):
    def grow(self, passed: str) -> str:
        home = fresh_dir("l301/home")
        env = make_env(home, now="2026-12-28T20:15:00+08:00")
        check = L / ".check"
        shutil.rmtree(check, ignore_errors=True)
        check.mkdir()
        order = grader.course_order(grader.course_info(COURSE))
        lessons = {lid: {"first_pass": "2026-12-01T20:00:00+08:00"} for lid in order[:order.index("3-1") + 1]}
        lessons["2-11"]["first_pass"] = passed
        (check / "progress.json").write_text(json.dumps({"version": 1, "lessons": lessons, "frontier": -1}), encoding="utf-8")
        old = [{"lesson": lid, "slot": 2, "leaf": True} for lid in order[:order.index("2-11")]]
        (check / "reviews.jsonl").write_text("".join(json.dumps(x) + "\n" for x in old), encoding="utf-8")
        run_check(["setup", str(L)], env)
        shown = run_check(["review"], env).stdout
        self.assertIn("（複習 2-11）", shown)
        return run_check(["review", "2-11:r1", "B"], env).stdout

    def test_leaf_only_on_another_day(self):
        self.assertIn("技能樹長出一片葉子", self.grow("2026-12-26T20:00:00+08:00"))
        self.assertIn("是同一天，先不算葉子", self.grow("2026-12-28T09:00:00+08:00"))


if __name__ == "__main__":
    unittest.main()
