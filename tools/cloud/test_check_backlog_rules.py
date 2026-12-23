#!/usr/bin/env python3
# check_backlog.check の規則（id の重複・見積もりの数字・列の数・正常な表）を一時ディレクトリの表で試験する。
# {"責務":{"main":"候補表の検査関数 check が、代表的な不良と正常な表を正しく判定するかを確かめる"},
#  "処理":["一時ディレクトリに表を書く","check を呼び、問題の文字列を調べる","正常な表では問題が出ないことを確かめる"],
#  "引数":[],"戻り値":"unittest の結果","副作用":{"ファイル":"一時ディレクトリにだけ書き、終了時に消す"}}
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import check_backlog  # noqa: E402

# 正常な行で使う設計書（リポジトリ内に実在するパス）
EXISTING_DOC = "docs/README.md"


class CheckBacklogRulesTest(unittest.TestCase):
    # {"責務":{"write_table":"与えた行を一時ディレクトリの TSV に書き、そのパスを返す"},
    #  "処理":["一時ディレクトリを作る","行を改行で連結して UTF-8 で書く"],
    #  "引数":{"lines":"TSV の各行（タブ区切りの文字列）のリスト"},"戻り値":"書いたファイルのパス（Path）"}
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self._tmp.cleanup)
        self.dir = Path(self._tmp.name)

    def write_table(self, lines):
        path = self.dir / "UNIT_BACKLOG.tsv"
        path.write_text("\n".join(lines) + "\n", encoding="utf-8")
        return path

    # {"責務":{"test_duplicate_id_is_reported":"同じ id が二行あると、重複の問題が一つ以上報告されることを確かめる"},
    #  "処理":["id が U1 の行を二つ含む表を作る","check を呼ぶ","id 重複の文言が含まれることを確かめる"],
    #  "引数":[],"戻り値":"なし（assert で判定）"}
    def test_duplicate_id_is_reported(self):
        path = self.write_table([
            f"U1\t1\t100\t作業A\t{EXISTING_DOC}",
            f"U1\t2\t200\t作業B\t{EXISTING_DOC}",
        ])
        problems = check_backlog.check(path)
        duplicates = [p for p in problems if "id が重複しています" in p and "U1" in p]
        self.assertEqual(len(duplicates), 1, problems)
        self.assertIn("2行目", duplicates[0])

    # {"責務":{"test_non_positive_integer_estimate_is_reported":"見積もりが正の整数でない行（文字・0・負数）が問題として報告されることを確かめる"},
    #  "処理":["見積もりが 'abc'、'0'、'-5' の三行を含む表を作る","check を呼ぶ","各行に見積もりの問題が出ることを確かめる"],
    #  "引数":[],"戻り値":"なし（assert で判定）"}
    def test_non_positive_integer_estimate_is_reported(self):
        path = self.write_table([
            f"U1\t1\tabc\t作業A\t{EXISTING_DOC}",
            f"U2\t2\t0\t作業B\t{EXISTING_DOC}",
            f"U3\t3\t-5\t作業C\t{EXISTING_DOC}",
        ])
        problems = check_backlog.check(path)
        estimate_problems = [p for p in problems if "見積もりが正の数字ではありません" in p]
        self.assertEqual(len(estimate_problems), 3, problems)
        for number in ("1行目", "2行目", "3行目"):
            self.assertTrue(any(p.startswith(number) for p in estimate_problems), problems)

    # {"責務":{"test_row_with_fewer_than_five_columns_is_reported":"列が 5 つに足りない行が、列の数の問題として報告されることを確かめる"},
    #  "処理":["四列だけの行と正常な行を含む表を作る","check を呼ぶ","四列の行が列数の問題になり、列数が 4 と記されることを確かめる"],
    #  "引数":[],"戻り値":"なし（assert で判定）"}
    def test_row_with_fewer_than_five_columns_is_reported(self):
        path = self.write_table([
            f"U1\t1\t100\t作業A",
            f"U2\t2\t200\t作業B\t{EXISTING_DOC}",
        ])
        problems = check_backlog.check(path)
        column_problems = [p for p in problems if "列が 5 つではありません" in p]
        self.assertEqual(len(column_problems), 1, problems)
        self.assertTrue(column_problems[0].startswith("1行目"), problems)
        self.assertIn("4 列", column_problems[0])

    # {"責務":{"test_clean_table_reports_no_problem":"全行が正しい形の表では、問題が一件も報告されないことを確かめる"},
    #  "処理":["id・順番・正の見積もり・作業名・実在する設計書を持つ二行の表を作る","check を呼ぶ","問題のリストが空であることを確かめる"],
    #  "引数":[],"戻り値":"なし（assert で判定）"}
    def test_clean_table_reports_no_problem(self):
        path = self.write_table([
            "# 候補表の見出しコメント",
            "",
            f"U1\t1\t100\t作業A\t{EXISTING_DOC}",
            f"U2\t2\t250\t作業B\t{EXISTING_DOC}",
        ])
        self.assertEqual(check_backlog.check(path), [])


if __name__ == "__main__":
    unittest.main()
