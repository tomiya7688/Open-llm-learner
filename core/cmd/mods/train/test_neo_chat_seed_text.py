import unittest

from neo_chat_seed_text import neo_chat_seed_text


class NeoChatSeedTextTest(unittest.TestCase):
    # 正常系: 整数の種と None の表示を確認する

    def test_formats_seed_number(self):
        self.assertEqual(neo_chat_seed_text(42), "種 42")

    def test_none_means_no_seed(self):
        self.assertEqual(neo_chat_seed_text(None), "種なし")

    # 境界値: 0 は有効な種、-1 は ValueError

    def test_zero_is_valid_seed(self):
        self.assertEqual(neo_chat_seed_text(0), "種 0")

    def test_large_seed(self):
        self.assertEqual(neo_chat_seed_text(2**31 - 1), "種 2147483647")

    def test_negative_raises(self):
        with self.assertRaises(ValueError):
            neo_chat_seed_text(-1)

    # 型エラー: float・str・bool は TypeError

    def test_float_raises_type_error(self):
        with self.assertRaises(TypeError):
            neo_chat_seed_text(1.0)

    def test_str_raises_type_error(self):
        with self.assertRaises(TypeError):
            neo_chat_seed_text("1")

    def test_bool_raises_type_error(self):
        with self.assertRaises(TypeError):
            neo_chat_seed_text(True)


if __name__ == "__main__":
    unittest.main()
