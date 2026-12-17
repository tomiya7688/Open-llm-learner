import unittest

from neo_encoding_name_check import encoding_name_check


class EncodingNameCheckTest(unittest.TestCase):
    # 正常系: 許可された4種が通ることを確認する

    def test_allowed_names_pass(self):
        for name in ("utf-8", "utf-8-sig", "shift_jis", "cp932"):
            with self.subTest(name=name):
                self.assertEqual(encoding_name_check(name), {"ok": True, "problems": []})

    # 境界値: 大文字小文字と類似名を確認する

    def test_case_is_ignored(self):
        self.assertEqual(encoding_name_check("UTF-8"), {"ok": True, "problems": []})
        self.assertEqual(encoding_name_check("Shift_JIS"), {"ok": True, "problems": []})

    def test_similar_but_different_name_is_rejected(self):
        result = encoding_name_check("utf8")
        self.assertFalse(result["ok"])
        self.assertEqual(len(result["problems"]), 1)

    def test_surrounding_space_is_not_trimmed(self):
        result = encoding_name_check(" utf-8")
        self.assertFalse(result["ok"])

    def test_empty_name_is_a_problem(self):
        result = encoding_name_check("")
        self.assertEqual(result, {"ok": False, "problems": ["エンコーディング名が空です"]})

    def test_unknown_name_keeps_original_spelling(self):
        result = encoding_name_check("EUC-JP")
        self.assertFalse(result["ok"])
        self.assertIn("EUC-JP", result["problems"][0])

    # 拒否系: str 以外の型を確認する

    def test_rejects_bytes(self):
        with self.assertRaises(TypeError):
            encoding_name_check(b"utf-8")

    def test_rejects_none(self):
        with self.assertRaises(TypeError):
            encoding_name_check(None)


if __name__ == "__main__":
    unittest.main()
