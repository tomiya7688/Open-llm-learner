import unittest

from neo_hash_format_check import neo_hash_format_check


class NeoHashFormatCheckTest(unittest.TestCase):
    # 正常系: 64 桁の小文字の 16 進数は ok

    def test_accepts_64_lowercase_hex_digits(self):
        self.assertEqual(
            neo_hash_format_check("0123456789abcdef" * 4),
            {"ok": True, "problems": []},
        )

    # 範囲境界: 長さ 63 と 65 は形式違い、大文字も形式違い

    def test_rejects_wrong_length(self):
        self.assertEqual(
            neo_hash_format_check("a" * 63),
            {"ok": False, "problems": ["ハッシュの形式が違う"]},
        )
        self.assertEqual(
            neo_hash_format_check("a" * 65),
            {"ok": False, "problems": ["ハッシュの形式が違う"]},
        )

    def test_rejects_uppercase_and_non_hex(self):
        self.assertEqual(
            neo_hash_format_check("A" * 64),
            {"ok": False, "problems": ["ハッシュの形式が違う"]},
        )
        self.assertEqual(
            neo_hash_format_check("g" * 64),
            {"ok": False, "problems": ["ハッシュの形式が違う"]},
        )

    # 拒否系: 型違いを確認する

    def test_rejects_non_str(self):
        with self.assertRaises(TypeError):
            neo_hash_format_check(None)
        with self.assertRaises(TypeError):
            neo_hash_format_check(b"a" * 64)


if __name__ == "__main__":
    unittest.main()
