import unittest

from neo_schema_column_count_check import neo_schema_column_count_check


class NeoSchemaColumnCountCheckTest(unittest.TestCase):
    # 正常系: 1 以上 64 以下（両端を含む）は ok になることを確認する

    def test_within_range_is_ok(self):
        self.assertEqual(neo_schema_column_count_check(1), {"ok": True, "problems": []})
        self.assertEqual(neo_schema_column_count_check(64), {"ok": True, "problems": []})

    # 異常系: 範囲外は problems に記録されることを確認する

    def test_out_of_range_reports_problem(self):
        expected = {"ok": False, "problems": ["項目数の範囲外"]}
        self.assertEqual(neo_schema_column_count_check(0), expected)
        self.assertEqual(neo_schema_column_count_check(65), expected)

    # 拒否系: 負の値と型違いを確認する

    def test_rejects_negative(self):
        with self.assertRaises(ValueError):
            neo_schema_column_count_check(-1)

    def test_rejects_bool_and_wrong_types(self):
        with self.assertRaises(TypeError):
            neo_schema_column_count_check(True)
        with self.assertRaises(TypeError):
            neo_schema_column_count_check(1.0)


if __name__ == "__main__":
    unittest.main()
