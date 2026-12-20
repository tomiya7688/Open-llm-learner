"""estimate_reading_minutes の単体試験です。"""

import unittest

from reading_time_estimate import estimate_reading_minutes


class EstimateReadingMinutesTest(unittest.TestCase):
    # 正常系・境界・例外（ValueError / TypeError）を確かめる試験群

    def test_zero_characters_returns_zero(self):
        # 0 文字は 0 分になる
        self.assertEqual(estimate_reading_minutes(0), 0)

    def test_default_speed_is_500_chars_per_minute(self):
        # 既定の読速 500 文字/分で割れる場合
        self.assertEqual(estimate_reading_minutes(1000), 2)

    def test_partial_minute_rounds_up(self):
        # 余りがあれば切り上げる（501 文字は 2 分）
        self.assertEqual(estimate_reading_minutes(501), 2)

    def test_one_character_is_one_minute(self):
        # 1 文字でも読むのに 1 分かかるとみなす
        self.assertEqual(estimate_reading_minutes(1), 1)

    def test_exact_boundary_does_not_add_minute(self):
        # ちょうど割り切れる境界（500 文字は 1 分）
        self.assertEqual(estimate_reading_minutes(500), 1)

    def test_custom_chars_per_minute(self):
        # 読速を指定した場合（300 文字/分で 1000 文字は 4 分）
        self.assertEqual(estimate_reading_minutes(1000, 300), 4)

    def test_chars_per_minute_one_returns_char_count(self):
        # 読速 1 の境界では文字数がそのまま分数になる
        self.assertEqual(estimate_reading_minutes(7, 1), 7)

    def test_negative_char_count_raises_value_error(self):
        # 負の文字数は ValueError
        with self.assertRaises(ValueError):
            estimate_reading_minutes(-1)

    def test_zero_chars_per_minute_raises_value_error(self):
        # 読速 0 は ValueError（0 で割らないため）
        with self.assertRaises(ValueError):
            estimate_reading_minutes(10, 0)

    def test_negative_chars_per_minute_raises_value_error(self):
        # 読速が負なら ValueError
        with self.assertRaises(ValueError):
            estimate_reading_minutes(10, -5)

    def test_float_char_count_raises_type_error(self):
        # 小数の文字数は TypeError
        with self.assertRaises(TypeError):
            estimate_reading_minutes(10.0)

    def test_string_char_count_raises_type_error(self):
        # 文字列の文字数は TypeError
        with self.assertRaises(TypeError):
            estimate_reading_minutes("100")

    def test_bool_char_count_raises_type_error(self):
        # bool は int の一種だが TypeError にする
        with self.assertRaises(TypeError):
            estimate_reading_minutes(True)

    def test_float_chars_per_minute_raises_type_error(self):
        # 読速が小数なら TypeError
        with self.assertRaises(TypeError):
            estimate_reading_minutes(100, 500.0)


if __name__ == "__main__":
    unittest.main()
