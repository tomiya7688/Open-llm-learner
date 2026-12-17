# neo_time_window_text.window_text の試験。正常系と拒否系を unittest で確かめる。標準ライブラリのみ。
import unittest

from neo_time_window_text import window_text


class WindowTextTest(unittest.TestCase):
    # 正常系: 仕様の例どおり、時を 2 桁の 0 埋めにして分を 00 にすること
    def test_normal_example(self):
        self.assertEqual(window_text(21, 7), "21:00〜07:00")

    # 正常系: 開始と終了が同じ時を受け入れ、0 埋めされること
    def test_same_hour_and_zero_padding(self):
        self.assertEqual(window_text(21, 21), "21:00〜21:00")
        self.assertEqual(window_text(0, 9), "00:00〜09:00")

    # 拒否系: 範囲外（負・24 以上）の時を ValueError にすること
    def test_rejects_out_of_range(self):
        with self.assertRaises(ValueError):
            window_text(-1, 7)
        with self.assertRaises(ValueError):
            window_text(21, 24)

    # 拒否系: bool・小数・文字列の時を TypeError にすること
    def test_rejects_wrong_type(self):
        with self.assertRaises(TypeError):
            window_text(True, 7)
        with self.assertRaises(TypeError):
            window_text(21, 7.0)
        with self.assertRaises(TypeError):
            window_text("21", 7)


if __name__ == "__main__":
    unittest.main()
