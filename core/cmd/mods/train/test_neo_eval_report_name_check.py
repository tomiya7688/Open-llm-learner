import unittest

from neo_eval_report_name_check import neo_eval_report_name_check


class NeoEvalReportNameCheckTest(unittest.TestCase):
    # 正常系: 空でなく 120 文字以下の名前は ok にする

    def test_normal_name_is_ok(self):
        self.assertEqual(neo_eval_report_name_check("第1回評価"), {"ok": True, "problems": []})

    def test_exactly_120_chars_is_ok(self):
        self.assertEqual(neo_eval_report_name_check("a" * 120), {"ok": True, "problems": []})

    # 異常系: 空白だけや 120 文字を超えた名前は problems に入れる

    def test_empty_is_not_ok(self):
        self.assertEqual(neo_eval_report_name_check(""), {"ok": False, "problems": ["名前が空"]})

    def test_spaces_only_is_not_ok(self):
        self.assertEqual(neo_eval_report_name_check("  　 "), {"ok": False, "problems": ["名前が空"]})

    def test_121_chars_is_not_ok(self):
        self.assertEqual(
            neo_eval_report_name_check("a" * 121),
            {"ok": False, "problems": ["名前が 120 文字を超える"]},
        )

    def test_str_is_type_error(self):
        with self.assertRaises(TypeError):
            neo_eval_report_name_check(None)


if __name__ == "__main__":
    unittest.main()
