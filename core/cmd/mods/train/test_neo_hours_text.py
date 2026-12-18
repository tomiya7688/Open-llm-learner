import unittest

from neo_hours_text import neo_hours_text


class NeoHoursTextTest(unittest.TestCase):
    # 正常系: 小数 1 桁の表示を確認する

    def test_formats_one_decimal(self):
        self.assertEqual(neo_hours_text(1.25), "1.2 時間")
        self.assertEqual(neo_hours_text(3.0), "3.0 時間")

    def test_accepts_int_and_zero(self):
        self.assertEqual(neo_hours_text(0), "0.0 時間")
        self.assertEqual(neo_hours_text(2), "2.0 時間")

    # 境界系: 0 は許し、負と無限大は拒否する

    def test_zero_boundary_and_negative_rejected(self):
        self.assertEqual(neo_hours_text(0.0), "0.0 時間")
        with self.assertRaises(ValueError):
            neo_hours_text(-0.1)

    def test_rejects_nonfinite(self):
        with self.assertRaises(ValueError):
            neo_hours_text(float("inf"))
        with self.assertRaises(ValueError):
            neo_hours_text(float("nan"))

    # 型系: 数値以外と bool は TypeError にする

    def test_rejects_bool_and_wrong_types(self):
        with self.assertRaises(TypeError):
            neo_hours_text(True)
        with self.assertRaises(TypeError):
            neo_hours_text("1.0")
        with self.assertRaises(TypeError):
            neo_hours_text(None)


if __name__ == "__main__":
    unittest.main()
