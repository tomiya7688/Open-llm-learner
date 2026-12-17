import unittest

from neo_checksum_short_text import neo_checksum_short_text

_HEX = "a1b2c3d4" + "e" * 56


class NeoChecksumShortTextTest(unittest.TestCase):
    # 正常系: 先頭 8 文字の表示を確認する

    def test_shows_first_eight_chars(self):
        self.assertEqual(neo_checksum_short_text(_HEX), "sha256 a1b2c3d4…")

    def test_lowercases_uppercase_input(self):
        self.assertEqual(neo_checksum_short_text(_HEX.upper()), "sha256 a1b2c3d4…")

    def test_zero_checksum(self):
        self.assertEqual(neo_checksum_short_text("0" * 64), "sha256 00000000…")

    def test_all_f_checksum(self):
        self.assertEqual(neo_checksum_short_text("f" * 64), "sha256 ffffffff…")

    def test_mixed_case_input(self):
        self.assertEqual(neo_checksum_short_text("AbCdEf12" + "0" * 56), "sha256 abcdef12…")

    def test_output_starts_with_prefix(self):
        self.assertTrue(neo_checksum_short_text(_HEX).startswith("sha256 "))

    def test_output_length_is_fixed(self):
        self.assertEqual(len(neo_checksum_short_text("1" * 64)), len("sha256 11111111…"))

    def test_only_first_eight_used(self):
        self.assertEqual(neo_checksum_short_text("12345678" + "9" * 56), "sha256 12345678…")

    # 拒否系: 形式違いと型違いを確認する

    def test_rejects_wrong_length(self):
        with self.assertRaises(ValueError):
            neo_checksum_short_text("a" * 63)
        with self.assertRaises(ValueError):
            neo_checksum_short_text("a" * 65)

    def test_rejects_non_hex(self):
        with self.assertRaises(ValueError):
            neo_checksum_short_text("g" * 64)

    def test_rejects_empty_string(self):
        with self.assertRaises(ValueError):
            neo_checksum_short_text("")

    def test_rejects_whitespace_inside(self):
        with self.assertRaises(ValueError):
            neo_checksum_short_text("a" * 63 + " ")

    def test_rejects_bytes(self):
        with self.assertRaises(TypeError):
            neo_checksum_short_text(b"a" * 64)

    def test_rejects_none(self):
        with self.assertRaises(TypeError):
            neo_checksum_short_text(None)

    def test_rejects_bool(self):
        with self.assertRaises(TypeError):
            neo_checksum_short_text(True)

    def test_rejects_int(self):
        with self.assertRaises(TypeError):
            neo_checksum_short_text(12345)


if __name__ == "__main__":
    unittest.main()
