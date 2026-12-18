import unittest

from neo_eval_report_name_text import neo_eval_report_name_text


class NeoEvalReportNameTextTest(unittest.TestCase):
    # 正常系: 前後の空白を除いて「報告: 名前」にする

    def test_plain_name(self):
        self.assertEqual(neo_eval_report_name_text("第1回評価"), "報告: 第1回評価")

    def test_surrounding_spaces_are_stripped(self):
        self.assertEqual(neo_eval_report_name_text("  月次 \t"), "報告: 月次")

    # 異常系: 空白だけは ValueError、型違いは TypeError にする

    def test_empty_is_value_error(self):
        with self.assertRaises(ValueError):
            neo_eval_report_name_text("")

    def test_spaces_only_is_value_error(self):
        with self.assertRaises(ValueError):
            neo_eval_report_name_text(" 　  ")

    def test_none_is_type_error(self):
        with self.assertRaises(TypeError):
            neo_eval_report_name_text(None)


if __name__ == "__main__":
    unittest.main()
