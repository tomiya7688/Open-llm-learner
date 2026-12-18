import unittest

from neo_share_name_check import neo_share_name_check


class NeoShareNameCheckTest(unittest.TestCase):
    # 正常系: 許可された文字と長さの境界を確認する

    def test_allowed_names_are_ok(self):
        self.assertEqual(neo_share_name_check("my-model_1.0"), {"ok": True, "problems": []})
        self.assertEqual(neo_share_name_check("a" * 80), {"ok": True, "problems": []})

    # 拒否系: 不正な文字・長さ・末尾改行を確認する

    def test_rejects_empty_or_too_long(self):
        self.assertFalse(neo_share_name_check("")["ok"])
        self.assertFalse(neo_share_name_check("a" * 81)["ok"])

    def test_rejects_forbidden_characters(self):
        self.assertFalse(neo_share_name_check("名前")["ok"])
        self.assertFalse(neo_share_name_check("a b")["ok"])
        self.assertFalse(neo_share_name_check("a/b")["ok"])

    def test_rejects_trailing_newline(self):
        self.assertFalse(neo_share_name_check("abc\n")["ok"])

    def test_rejects_non_str(self):
        with self.assertRaises(TypeError):
            neo_share_name_check(None)


if __name__ == "__main__":
    unittest.main()
