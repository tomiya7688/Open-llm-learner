import unittest

from neo_window_label_text_u9093 import neo_window_label_text_u9093


class TestNeoWindowLabelTextU9093(unittest.TestCase):
    # 正常系: 通常の窓の表示
    def test_normal_label(self):
        self.assertEqual(neo_window_label_text_u9093(9, 17), "09:00〜17:00")

    # 境界: 0 と 23 は 2 桁で表示する
    def test_boundary_hours(self):
        self.assertEqual(neo_window_label_text_u9093(0, 23), "00:00〜23:00")

    # 正常系: 夜をまたぐ窓も開始と終了の順に表示する
    def test_wrap_label(self):
        self.assertEqual(neo_window_label_text_u9093(22, 6), "22:00〜06:00")

    # 型エラー: bool と文字列は TypeError
    def test_type_error(self):
        with self.assertRaises(TypeError):
            neo_window_label_text_u9093(True, 5)
        with self.assertRaises(TypeError):
            neo_window_label_text_u9093(1, "5")

    # 範囲外は ValueError
    def test_range_error(self):
        with self.assertRaises(ValueError):
            neo_window_label_text_u9093(24, 5)
        with self.assertRaises(ValueError):
            neo_window_label_text_u9093(1, -1)


if __name__ == "__main__":
    unittest.main()
