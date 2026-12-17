import unittest

from neo_name_length_check import check_name_length


class CheckNameLengthTest(unittest.TestCase):
    # 正常系: 1〜64 文字で空白が無ければ ok になることを確認する

    def test_accepts_normal_name(self):
        result = check_name_length("my-model")
        self.assertTrue(result["ok"])
        self.assertEqual(result["length"], 8)
        self.assertEqual(result["problems"], [])

    # 境界値: 1 文字と 64 文字は含み、0 文字と 65 文字は問題にする

    def test_length_boundaries(self):
        self.assertTrue(check_name_length("a")["ok"])
        self.assertTrue(check_name_length("a" * 64)["ok"])
        self.assertFalse(check_name_length("")["ok"])
        self.assertFalse(check_name_length("a" * 65)["ok"])

    def test_counts_characters_not_bytes(self):
        result = check_name_length("日本語")
        self.assertTrue(result["ok"])
        self.assertEqual(result["length"], 3)

    def test_too_long_reports_length(self):
        result = check_name_length("a" * 70)
        self.assertFalse(result["ok"])
        self.assertEqual(result["length"], 70)
        self.assertIn("70", result["problems"][0])

    def test_leading_or_trailing_space_is_problem(self):
        for name in (" name", "name ", "\tname"):
            result = check_name_length(name)
            self.assertFalse(result["ok"], repr(name))
            self.assertIn("空白", result["problems"][0])

    # 型エラー: str 以外を拒否する

    def test_rejects_non_string(self):
        for name in (None, 12, ["name"]):
            with self.assertRaises(TypeError):
                check_name_length(name)


if __name__ == "__main__":
    unittest.main()
