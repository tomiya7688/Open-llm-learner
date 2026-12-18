import unittest

from neo_hours_left_text import neo_hours_left_text


class NeoHoursLeftTextTest(unittest.TestCase):
    # 正常系: 小数 1 桁の表示を確認する

    def test_formats_one_decimal(self):
        self.assertEqual(neo_hours_left_text(2.5), "あと 2.5 時間")

    def test_int_gets_one_decimal(self):
        self.assertEqual(neo_hours_left_text(3), "あと 3.0 時間")

    def test_zero_is_valid(self):
        self.assertEqual(neo_hours_left_text(0.0), "あと 0.0 時間")

    # 拒否系: 範囲外と型違いを確認する

    def test_rejects_negative_or_nonfinite(self):
        with self.assertRaises(ValueError):
            neo_hours_left_text(-0.1)
        with self.assertRaises(ValueError):
            neo_hours_left_text(float("nan"))

    def test_rejects_bool_and_wrong_types(self):
        with self.assertRaises(TypeError):
            neo_hours_left_text(True)
        with self.assertRaises(TypeError):
            neo_hours_left_text("2.5")


if __name__ == "__main__":
    unittest.main()
