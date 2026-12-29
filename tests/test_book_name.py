"""學員寫作業的資料夾：前兩級叫「帳本」（影片拍到的就是這兩個字），3-1 起叫「作業本（ledger）」。
每一句印得到這個名字的提示都真的走一次：start、作答檔留空白、作答檔不見。"""
from __future__ import annotations

import shutil
import unittest

from _support import COURSE, WS, fresh_dir  # noqa: E402

from engine import grader  # noqa: E402

BASE = WS / "book_name"
CASES = {"0-5": ("lessons/0-5/error_match.txt", "帳本"), "3-1": ("lessons/3-1/find.txt", "作業本（ledger）")}


def answers(lid: str, ledger):
    les = grader.load_lesson(lid, COURSE)
    only = [c for c in les.checks if c["type"] == "answers"][:1]
    return grader.evaluate(les, ledger, only=only).results


class BookName(unittest.TestCase):
    def test_by_level(self) -> None:
        for lesson_id in ("0-5", "1-12", "1-12B", "1-C2", "2-11", "2-12"):
            self.assertEqual(grader.book_name(lesson_id), "帳本", lesson_id)
        for lesson_id in ("3-1", "3-6", "3-6B", "4-1"):
            self.assertEqual(grader.book_name(lesson_id), "作業本（ledger）", lesson_id)

    def test_blank_answer_says_where(self) -> None:
        for lid, (rel, name) in CASES.items():
            ledger = fresh_dir(BASE / f"blank_{lid}")
            shutil.copytree(COURSE / "lessons" / lid / "start", ledger / "lessons" / lid)
            r = answers(lid, ledger)[0]
            self.assertFalse(r.ok)
            self.assertIn(f"還沒作答：打開{name}裡的 {rel}", r.detail)

    def test_missing_answer_file_says_where(self) -> None:
        for lid, (rel, name) in CASES.items():
            ledger = fresh_dir(BASE / f"missing_{lid}")
            r = answers(lid, ledger)[0]
            self.assertFalse(r.ok)
            self.assertIn(rel, r.detail)
            if "複製到" in r.detail:
                self.assertIn(f"複製到{name}。", r.detail)


if __name__ == "__main__":
    unittest.main()
