import unittest

from neo_hours_text_check import hours_text_check


class HoursTextCheckTest(unittest.TestCase):
    # 正常系: 範囲内の時間が「約 X 時間」の形になることを確認する

    def test_float_hours_text(self):
        self.assertEqual(hours_text_check(2.5), {"ok": True, "problems": [], "text": "約 2.5 時間"})

    def test_int_hours_text_has_one_decimal(self):
        self.assertEqual(hours_text_check(2)["text"], "約 2.0 時間")

    def test_half_is_rounded_up(self):
        # 2.25 は小数 1 桁で 2.3 になる（.5 は切り上げ）
        self.assertEqual(hours_text_check(2.25)["text"], "約 2.3 時間")

    # 境界値: 0 と 1000 は有効、その外側は範囲外にする

    def test_lower_boundary_zero_is_ok(self):
        self.assertEqual(hours_text_check(0)["text"], "約 0.0 時間")

    def test_negative_zero_shows_no_sign(self):
        self.assertEqual(hours_text_check(-0.0)["text"], "約 0.0 時間")

    def test_upper_boundary_1000_is_ok(self):
        self.assertTrue(hours_text_check(1000)["ok"])

    def test_just_above_1000_is_out_of_range(self):
        result = hours_text_check(1000.1)
        self.assertFalse(result["ok"])
        self.assertEqual(result["text"], "")
        self.assertEqual(len(result["problems"]), 1)

    # 値エラー: 負の値、NaN、無限大は範囲外として problems に入れる

    def test_negative_is_out_of_range(self):
        result = hours_text_check(-0.1)
        self.assertFalse(result["ok"])
        self.assertEqual(result["text"], "")

    def test_nan_and_infinity_are_out_of_range(self):
        for value in [float("nan"), float("inf"), float("-inf")]:
            with self.subTest(value=value):
                self.assertFalse(hours_text_check(value)["ok"])

    # 型エラー: bool と数値以外を拒否することを確認する

    def test_rejects_bool_and_non_numbers(self):
        for value in [True, False, "2", None]:
            with self.subTest(value=value):
                with self.assertRaises(TypeError):
                    hours_text_check(value)


if __name__ == "__main__":
    unittest.main()
