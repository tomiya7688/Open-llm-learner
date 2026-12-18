import unittest

from neo_temp_label import neo_temp_label


class TempLabelTest(unittest.TestCase):
    # 正常系: 小数 1 桁の表示を確認する

    def test_formats_one_decimal(self):
        self.assertEqual(neo_temp_label(36.54), "36.5 ℃")
        self.assertEqual(neo_temp_label(20), "20.0 ℃")

    def test_accepts_range_boundaries(self):
        self.assertEqual(neo_temp_label(0.0), "0.0 ℃")
        self.assertEqual(neo_temp_label(85.0), "85.0 ℃")

    # 範囲境界: 絶対零度より下は拒否する

    def test_rejects_below_absolute_zero(self):
        with self.assertRaises(ValueError):
            neo_temp_label(-273.16)

    def test_rejects_nonfinite(self):
        with self.assertRaises(ValueError):
            neo_temp_label(float("nan"))
        with self.assertRaises(ValueError):
            neo_temp_label(float("inf"))

    # 型エラー: bool と文字列などを拒否する

    def test_rejects_bool_and_wrong_types(self):
        with self.assertRaises(TypeError):
            neo_temp_label(True)
        with self.assertRaises(TypeError):
            neo_temp_label("36.5")
        with self.assertRaises(TypeError):
            neo_temp_label(None)


if __name__ == "__main__":
    unittest.main()
