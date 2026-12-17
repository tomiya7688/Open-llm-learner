import unittest

from neo_idle_percent_text import idle_percent_line


class IdlePercentLineTest(unittest.TestCase):
    # 正常系: 通常の値の表示を確認する

    def test_shows_percent(self):
        self.assertEqual(idle_percent_line(75), "待機 75%")

    def test_shows_middle_value(self):
        self.assertEqual(idle_percent_line(42), "待機 42%")

    # 境界値: 0 と 100 を確認する

    def test_accepts_lower_bound(self):
        self.assertEqual(idle_percent_line(0), "待機 0%")

    def test_accepts_upper_bound(self):
        self.assertEqual(idle_percent_line(100), "待機 100%")

    # 型エラー: bool と float を拒否することを確認する

    def test_rejects_bool_and_float(self):
        with self.assertRaises(TypeError):
            idle_percent_line(True)
        with self.assertRaises(TypeError):
            idle_percent_line(75.0)

    # 値エラー: 範囲外を拒否することを確認する

    def test_rejects_out_of_range(self):
        with self.assertRaises(ValueError):
            idle_percent_line(-1)
        with self.assertRaises(ValueError):
            idle_percent_line(101)


if __name__ == "__main__":
    unittest.main()
