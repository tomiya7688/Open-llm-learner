# retention_report.report_retention の単体試験（dry run の報告文だけを確かめる）。
# {"責務":{"module":"報告文の内容と、不正な引数の伝播を確かめる"},
#  "処理":["削除候補なし・削除候補あり・名前の連結・空の一覧・不正値の伝播を試す"],
#  "引数":{},"戻り値":{},"副作用":{"ファイル":"なし"}}
import unittest

from retention_report import report_retention

# 試験用の 3 世代（step の古い順に 100, 200, 300。各 10 バイト）
SAMPLE = [
    {"name": "checkpoint-step00000100.pt", "step": 100, "bytes": 10},
    {"name": "checkpoint-step00000200.pt", "step": 200, "bytes": 10},
    {"name": "checkpoint-step00000300.pt", "step": 300, "bytes": 10},
]


# {"責務":{"ReportRetentionTest":"report_retention の報告文を試験するテストケースの集まり"},
#  "補足":["ファイルを使わず、与えた一覧だけで確かめる"]}
class ReportRetentionTest(unittest.TestCase):

    # {"責務":{"test_no_deletion_candidates":"上限に収まる時は削除候補なしと書くことを確かめる"},
    #  "処理":["件数 3・合計 100 で報告を作る","削除候補が「なし」になることと、残す一覧が新しい順であることを確かめる"],
    #  "引数":{},"戻り値":{},"副作用":{"ファイル":"なし"}}
    def test_no_deletion_candidates(self):
        text = report_retention(SAMPLE, 3, 100)
        self.assertIn("削除候補: なし", text)
        self.assertIn(
            "残す: checkpoint-step00000300.pt、checkpoint-step00000200.pt、checkpoint-step00000100.pt",
            text,
        )

    # {"責務":{"test_deletion_candidates":"件数を超える古い世代が削除候補として書かれることを確かめる"},
    #  "処理":["件数 2 で報告を作る","古い step 100 が削除候補に入り、「実際には消しません」の表示が付くことを確かめる"],
    #  "引数":{},"戻り値":{},"副作用":{"ファイル":"なし"}}
    def test_deletion_candidates(self):
        text = report_retention(SAMPLE, 2, 100)
        self.assertIn("削除候補（実際には消しません）: checkpoint-step00000100.pt", text)
        self.assertNotIn("削除候補: なし", text)

    # {"責務":{"test_names_joined_with_japanese_comma":"名前が「、」で繋がって書かれることを確かめる"},
    #  "処理":["件数 2 で報告を作る","残す行と削除候補行の区切りが「、」であることを確かめる（半角カンマでないこと）"],
    #  "引数":{},"戻り値":{},"副作用":{"ファイル":"なし"}}
    def test_names_joined_with_japanese_comma(self):
        text = report_retention(SAMPLE, 2, 100)
        self.assertIn("残す: checkpoint-step00000300.pt、checkpoint-step00000200.pt", text)
        self.assertNotIn(",", text)

    # {"責務":{"test_header_line_uses_given_limits":"1 行目が与えた件数と合計バイトの上限を書くことを確かめる"},
    #  "処理":["件数 2・合計 100 で報告を作る","1 行目が「保存の上限: 件数 2・合計 100 バイト」と完全に一致することを確かめる"],
    #  "引数":{},"戻り値":{},"副作用":{"ファイル":"なし"}}
    def test_header_line_uses_given_limits(self):
        text = report_retention(SAMPLE, 2, 100)
        self.assertEqual(text.splitlines()[0], "保存の上限: 件数 2・合計 100 バイト")

    # {"責務":{"test_empty_list_reports_none":"世代が無い時は残す・削除候補とも「なし」と書くことを確かめる"},
    #  "処理":["空の一覧で報告を作る","残す行が「なし」、削除候補行が「なし」になることを確かめる"],
    #  "引数":{},"戻り値":{},"副作用":{"ファイル":"なし"}}
    def test_empty_list_reports_none(self):
        text = report_retention([], 2, 100)
        self.assertIn("残す: なし", text)
        self.assertIn("削除候補: なし", text)

    # {"責務":{"test_validation_error_propagates":"plan_retention の ValueError がそのまま伝わることを確かめる"},
    #  "処理":["件数 0 と合計 0 で報告を作り、ValueError になることを確かめる","報告文は作られないことを確かめる"],
    #  "引数":{},"戻り値":{},"副作用":{"ファイル":"なし"}}
    def test_validation_error_propagates(self):
        with self.assertRaises(ValueError):
            report_retention(SAMPLE, 0, 100)
        with self.assertRaises(ValueError):
            report_retention(SAMPLE, 2, 0)

    # {"責務":{"test_bool_max_count_rejected":"bool の件数が plan_retention で拒否されることを確かめる"},
    #  "処理":["件数に True を渡して ValueError になることを確かめる"],
    #  "引数":{},"戻り値":{},"副作用":{"ファイル":"なし"}}
    def test_bool_max_count_rejected(self):
        with self.assertRaises(ValueError):
            report_retention(SAMPLE, True, 100)


if __name__ == "__main__":
    unittest.main()
