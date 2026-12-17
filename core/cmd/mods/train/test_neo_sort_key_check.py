import unittest

from neo_sort_key_check import neo_sort_key_check


class NeoSortKeyCheckTest(unittest.TestCase):
    # 正常系: 3 種の対応済みキーを確認する

    def test_name_is_ok(self):
        self.assertEqual(neo_sort_key_check("name"), {"ok": True, "problems": []})

    def test_date_is_ok(self):
        self.assertTrue(neo_sort_key_check("date")["ok"])

    def test_size_is_ok(self):
        self.assertTrue(neo_sort_key_check("size")["ok"])

    def test_result_has_empty_problems_when_ok(self):
        self.assertEqual(neo_sort_key_check("date")["problems"], [])

    # 異常系: 未知の値と型違いを確認する

    def test_unknown_key_is_rejected(self):
        self.assertEqual(
            neo_sort_key_check("price"),
            {"ok": False, "problems": ["未知の並び順"]},
        )

    def test_uppercase_is_rejected(self):
        self.assertFalse(neo_sort_key_check("Name")["ok"])

    def test_empty_string_is_rejected(self):
        self.assertFalse(neo_sort_key_check("")["ok"])

    def test_whitespace_padded_is_rejected(self):
        self.assertFalse(neo_sort_key_check(" name ")["ok"])

    def test_non_str_raises_type_error(self):
        with self.assertRaises(TypeError):
            neo_sort_key_check(None)
        with self.assertRaises(TypeError):
            neo_sort_key_check(1)

    def test_bool_raises_type_error(self):
        with self.assertRaises(TypeError):
            neo_sort_key_check(False)

    def test_all_valid_keys_return_dict(self):
        for key in ("name", "date", "size"):
            self.assertIsInstance(neo_sort_key_check(key), dict)

    def test_size_exact_result(self):
        self.assertEqual(neo_sort_key_check("size"), {"ok": True, "problems": []})

    def test_date_exact_result(self):
        self.assertEqual(neo_sort_key_check("date"), {"ok": True, "problems": []})

    def test_result_keys_are_ok_and_problems(self):
        self.assertEqual(set(neo_sort_key_check("name").keys()), {"ok", "problems"})

    def test_plural_key_is_rejected(self):
        self.assertFalse(neo_sort_key_check("names")["ok"])

    def test_uppercase_date_is_rejected(self):
        self.assertFalse(neo_sort_key_check("DATE")["ok"])


if __name__ == "__main__":
    unittest.main()
