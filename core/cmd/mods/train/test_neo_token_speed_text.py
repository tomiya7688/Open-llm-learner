import unittest

from neo_token_speed_text import neo_token_speed_text


class NeoTokenSpeedTextTest(unittest.TestCase):
    # 正常系: 毎秒の値を小数 1 桁で表示することを確認する

    def test_shows_one_decimal_place(self):
        self.assertEqual(neo_token_speed_text(100, 4.0), "毎秒 25.0 トークン")
        self.assertEqual(neo_token_speed_text(10, 3.0), "毎秒 3.3 トークン")

    def test_rounds_half_up_at_first_decimal(self):
        # 2.25 は小数 1 桁で 2.3（.5 切り上げ）
        self.assertEqual(neo_token_speed_text(9, 4.0), "毎秒 2.3 トークン")

    def test_zero_tokens_is_zero_speed(self):
        self.assertEqual(neo_token_speed_text(0, 2.0), "毎秒 0.0 トークン")

    # 拒否系: 範囲外と型違いを確認する

    def test_rejects_negative_tokens(self):
        with self.assertRaises(ValueError):
            neo_token_speed_text(-1, 1.0)

    def test_rejects_zero_or_nonfinite_seconds(self):
        with self.assertRaises(ValueError):
            neo_token_speed_text(1, 0.0)
        with self.assertRaises(ValueError):
            neo_token_speed_text(1, float("inf"))

    def test_rejects_bool_and_wrong_types(self):
        with self.assertRaises(TypeError):
            neo_token_speed_text(True, 1.0)
        with self.assertRaises(TypeError):
            neo_token_speed_text(1, True)
        with self.assertRaises(TypeError):
            neo_token_speed_text(1.0, 1.0)


if __name__ == "__main__":
    unittest.main()
