#!/usr/bin/env python3
# 作業表の完了行の ID 重複検査（V4122）の試験。候補表と完了表の ID の重なりを、一時ファイルで確かめる。
# {"責務":{"test_check_backlog_dup":"完了表と候補表の ID の重複が見つかり、重なりだけで終了コードが 1 になることを確かめる"},
#  "処理":["一時フォルダに候補表と完了表を書く","重なりの数・内容・終了コードを確かめる","完了表の中だけの重複は終了コードを変えないことを確かめる"],
#  "引数":[],"戻り値":[],"副作用":{"ファイル":"一時ディレクトリだけを書く（試験の後に消す）"}}
import contextlib
import io
import shutil
import tempfile
import unittest
from pathlib import Path
from unittest import mock

import check_backlog

DOC = ".claude/cloud-rules/UNIT_BACKLOG.tsv"
HEADER = "# id\t順番\t見積もり行数\t作業\t設計書\n"


class CheckBacklogDupTest(unittest.TestCase):
    # {"責務":{"CheckBacklogDupTest":"完了表と候補表の ID の重複検査の判定を確かめる試験"},"処理":["一時フォルダに二つの表を書く","check_done_overlap と main の結果を確かめる"],"引数":[],"戻り値":[],"副作用":{"ファイル":"一時フォルダ"}}

    def setUp(self):
        # {"責務":{"setUp":"試験ごとに一時フォルダを作り、候補表と完了表のパスを用意する"},"処理":["一時フォルダを作る","候補表と完了表のパスを決める"],"引数":[],"戻り値":"なし","副作用":"一時フォルダを作る"}
        self.dir = Path(tempfile.mkdtemp())
        self.backlog = self.dir / "UNIT_BACKLOG.tsv"
        self.done = self.dir / "UNIT_BACKLOG_DONE.tsv"

    def tearDown(self):
        # {"責務":{"tearDown":"試験で作った一時フォルダを消す"},"処理":["一時フォルダを再帰的に消す"],"引数":[],"戻り値":"なし","副作用":"一時フォルダを消す"}
        shutil.rmtree(self.dir, ignore_errors=True)

    def _write(self, backlog_body, done_body=None):
        # {"責務":{"_write":"候補表と（あれば）完了表を一時フォルダに書く"},"処理":["候補表に見出しと本文を書く","完了表が指定されていれば書く"],"引数":{"backlog_body":"候補表の行","done_body":"完了表の行（無ければ None）"},"戻り値":"なし","副作用":"一時フォルダにファイルを書く"}
        self.backlog.write_text(HEADER + backlog_body, encoding="utf-8")
        if done_body is not None:
            self.done.write_text(done_body, encoding="utf-8")

    def test_single_overlap_is_found_with_its_id(self):
        # {"責務":{"test_single_overlap_is_found_with_its_id":"一つの ID が両方の表にあると、その ID を含む一行の問題になることを確かめる"}}
        # 完了表にある ID が候補表に残っていれば、その ID を名指しする
        self._write(f"B\t2\t300\t作業B\t{DOC}\nC\t3\t300\t作業C\t{DOC}\n", f"A\t1\t300\t作業A\t{DOC}\nB\t1\t300\t作業B\t{DOC}\n")
        with mock.patch.object(check_backlog, "DONE", self.done):
            problems = check_backlog.check_done_overlap(self.backlog, self.done)
        self.assertEqual(len(problems), 1)
        self.assertIn("B", problems[0])
        self.assertNotIn("C", problems[0])

    def test_several_overlaps_are_all_reported_in_sorted_order(self):
        # {"責務":{"test_several_overlaps_are_all_reported_in_sorted_order":"重なりが複数あれば全て、ID の昇順で報告されることを確かめる"}}
        # 重なりは全て報告され、順番は ID の昇順になる
        self._write(f"Z\t1\t300\t作業Z\t{DOC}\nM\t2\t300\t作業M\t{DOC}\nX\t3\t300\t作業X\t{DOC}\n",
                    f"M\t1\t300\t作業M\t{DOC}\nZ\t2\t300\t作業Z\t{DOC}\n")
        problems = check_backlog.check_done_overlap(self.backlog, self.done)
        self.assertEqual(len(problems), 2)
        self.assertIn("M", problems[0])
        self.assertIn("Z", problems[1])

    def test_no_overlap_gives_no_problem(self):
        # {"責務":{"test_no_overlap_gives_no_problem":"重なりが無ければ問題が無いことを確かめる"}}
        # 完了表と候補表の ID が別々なら問題は無い
        self._write(f"B\t2\t300\t作業B\t{DOC}\n", f"A\t1\t300\t作業A\t{DOC}\n")
        self.assertEqual(check_backlog.check_done_overlap(self.backlog, self.done), [])

    def test_missing_done_table_gives_no_problem(self):
        # {"責務":{"test_missing_done_table_gives_no_problem":"完了表が無い時は比べる相手が無いので問題が無いことを確かめる"}}
        # 完了表が無ければ何も検出しない
        self._write(f"B\t2\t300\t作業B\t{DOC}\n")
        self.assertEqual(check_backlog.check_done_overlap(self.backlog, self.dir / "none.tsv"), [])

    def test_comment_and_blank_lines_are_not_ids(self):
        # {"責務":{"test_comment_and_blank_lines_are_not_ids":"# の行と空行は ID として数えず、重なりの対象にしないことを確かめる"}}
        # 見出しの # 行や空行は重なりとみなさない
        self._write(f"\n# B は後で\nC\t2\t300\t作業C\t{DOC}\n", f"\n# C の注釈\nA\t1\t300\t作業A\t{DOC}\n")
        self.assertEqual(check_backlog.check_done_overlap(self.backlog, self.done), [])

    def test_main_returns_1_for_overlap_and_names_the_id(self):
        # {"責務":{"test_main_returns_1_for_overlap_and_names_the_id":"main が重なりで 1 を返し、表示に ID を含むことを確かめる"}}
        # 重なりがあれば終了コードは 1 で、表示に ID が出る
        self._write(f"Q\t2\t300\t作業Q\t{DOC}\n", f"Q\t1\t300\t作業Q\t{DOC}\n")
        out = io.StringIO()
        with mock.patch.object(check_backlog, "DONE", self.done), \
                mock.patch("sys.argv", ["check_backlog.py", str(self.backlog)]), \
                contextlib.redirect_stdout(out):
            self.assertEqual(check_backlog.main(), 1)
        self.assertIn("Q", out.getvalue())

    def test_main_returns_0_when_done_has_only_internal_duplicate(self):
        # {"責務":{"test_main_returns_0_when_done_has_only_internal_duplicate":"完了表の中だけの重複は警告で、終了コードは 0 のままであることを確かめる"}}
        # 完了表の中だけの重複は警告のみで、候補表と重ならなければ 0
        self._write(f"B\t2\t300\t作業B\t{DOC}\n", f"A\t1\t300\t作業A\t{DOC}\nA\t2\t300\t作業A2\t{DOC}\n")
        out = io.StringIO()
        with mock.patch.object(check_backlog, "DONE", self.done), \
                mock.patch("sys.argv", ["check_backlog.py", str(self.backlog)]), \
                contextlib.redirect_stdout(out):
            self.assertEqual(check_backlog.main(), 0)
        self.assertIn("警告", out.getvalue())


if __name__ == "__main__":
    unittest.main()
