#!/usr/bin/env python3
# 候補表の検査（check_backlog.py）の判定を、正しい例と誤った例で確かめる試験。
# {"責務":{"CheckBacklogTest":"候補表の検査が、正しい表を通し、列の数・id の重複・見積もり・設計書の誤りを見つけることを確かめる"},
#  "処理":["一時フォルダに候補表を書き、検査の関数に渡す","問題の有無と内容を確かめる"],
#  "引数":[],"戻り値":[],"副作用":{"ファイル":"一時ディレクトリだけを書く"}}
import shutil
import tempfile
import unittest
from pathlib import Path

import check_backlog

DOC = ".claude/cloud-rules/UNIT_BACKLOG.tsv"
HEADER = "# id\t順番\t見積もり行数\t作業\t設計書\n"


class CheckBacklogTest(unittest.TestCase):
    # {"責務":{"CheckBacklogTest":"候補表の検査の誤りの種類ごとに、問題が見つかることを確かめる"},
    #  "処理":["一時フォルダに表を書き、検査の関数の結果を確かめる"]}

    def setUp(self):
        # {"責務":{"setUp":"一時フォルダを用意する"},"処理":["作ったフォルダを後で消す登録をする"]}
        self.dir = Path(tempfile.mkdtemp(prefix="check-backlog-test-"))

    def tearDown(self):
        # {"責務":{"tearDown":"一時フォルダを消す"},"処理":["作ったフォルダを消す"]}
        shutil.rmtree(self.dir, ignore_errors=True)

    def check(self, body):
        # {"責務":{"check":"本文のある候補表を書き、検査の問題のリストを返す"},
        #  "処理":["見出しと本文を書く","check_backlog.check を呼ぶ"],"引数":{"body":"候補表の行（TSV）"},"戻り値":"問題の文字列のリスト"}
        path = self.dir / "UNIT_BACKLOG.tsv"
        path.write_text(HEADER + body, encoding="utf-8")
        return check_backlog.check(path)

    def test_valid_table_has_no_problem(self):
        # {"責務":{"test_valid_table_has_no_problem":"正しい候補表は問題が無いことを確かめる"}}
        # 設計書は実在するパスを使う（リポジトリ内の既存の文書）
        row = f"A\t1\t300\t作業A\t{DOC}\n"
        self.assertEqual(self.check(row), [])

    def test_wrong_column_count_is_found(self):
        # {"責務":{"test_wrong_column_count_is_found":"列の数が 5 つでない行を見つけることを確かめる"}}
        problems = self.check("A\t1\t300\t作業A\n")
        self.assertTrue(any("列が 5 つ" in p for p in problems), problems)

    def test_duplicate_id_is_found(self):
        # {"責務":{"test_duplicate_id_is_found":"id が重複した行を見つけることを確かめる"}}
        row = f"A\t1\t300\t作業A\t{DOC}\n"
        problems = self.check(row + row)
        self.assertTrue(any("重複" in p for p in problems), problems)

    def test_non_numeric_estimate_is_found(self):
        # {"責務":{"test_non_numeric_estimate_is_found":"見積もりが数字でない行を見つけることを確かめる"}}
        problems = self.check(f"A\t1\t約300\t作業A\t{DOC}\n")
        self.assertTrue(any("見積もり" in p for p in problems), problems)

    def test_missing_design_doc_is_found(self):
        # {"責務":{"test_missing_design_doc_is_found":"設計書が実在しない行を見つけることを確かめる"}}
        problems = self.check("A\t1\t300\t作業A\tdocs/design/no-such-doc.md\n")
        self.assertTrue(any("設計書が見つかりません" in p for p in problems), problems)

    def test_id_in_both_backlog_and_done_is_found(self):
        # {"責務":{"test_id_in_both_backlog_and_done_is_found":"同じ id が候補表と完了表の両方に残っていると見つかることを確かめる"}}
        backlog = self.dir / "UNIT_BACKLOG.tsv"
        done = self.dir / "UNIT_BACKLOG_DONE.tsv"
        backlog.write_text(HEADER + f"A\t1\t300\t作業A\t{DOC}\nB\t2\t300\t作業B\t{DOC}\n", encoding="utf-8")
        done.write_text("# 完了\nA\t1\t300\t作業A\t" + DOC + "\n", encoding="utf-8")
        problems = check_backlog.check_done_overlap(backlog, done)
        self.assertEqual(len(problems), 1, problems)
        self.assertIn("A", problems[0])

    def test_no_overlap_has_no_problem(self):
        # {"責務":{"test_no_overlap_has_no_problem":"候補表と完了表の id が重ならなければ問題が無いことを確かめる"}}
        backlog = self.dir / "UNIT_BACKLOG.tsv"
        done = self.dir / "UNIT_BACKLOG_DONE.tsv"
        backlog.write_text(HEADER + f"B\t2\t300\t作業B\t{DOC}\n", encoding="utf-8")
        done.write_text(f"A\t1\t300\t作業A\t{DOC}\n", encoding="utf-8")
        self.assertEqual(check_backlog.check_done_overlap(backlog, done), [])


if __name__ == "__main__":
    unittest.main()
