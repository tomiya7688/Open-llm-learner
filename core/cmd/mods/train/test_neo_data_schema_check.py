# 判断: 純粋関数の試験。副作用なし。

import unittest

from neo_data_schema_check import neo_data_schema_check


class TestNeoDataSchemaCheck(unittest.TestCase):
    # 正常系: 空でなく重複の無い一覧は ok になる
    def test_unique_non_empty_names_are_ok(self):
        self.assertEqual(
            neo_data_schema_check(["text", "label"]),
            {"ok": True, "problems": []},
        )

    # 境界: 空の一覧は「項目名が空」になる
    def test_empty_list_reports_problem(self):
        self.assertEqual(
            neo_data_schema_check([]),
            {"ok": False, "problems": ["項目名が空"]},
        )

    # 境界: 重複があると「項目名が重複」になる
    def test_duplicate_names_report_problem(self):
        result = neo_data_schema_check(["a", "b", "a"])
        self.assertFalse(result["ok"])
        self.assertEqual(result["problems"], ["項目名が重複"])

    # 型エラー: list 以外、要素が str 以外（bool を含む）は TypeError
    def test_wrong_types_raise_type_error(self):
        with self.assertRaises(TypeError):
            neo_data_schema_check("text")
        with self.assertRaises(TypeError):
            neo_data_schema_check(["ok", 1])
        with self.assertRaises(TypeError):
            neo_data_schema_check([True])


if __name__ == "__main__":
    unittest.main()
