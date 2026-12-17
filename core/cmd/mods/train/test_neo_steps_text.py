# neo_steps_text の試験。正常な歩数の表示と拒否される値を確かめる。標準ライブラリ unittest のみ。ネットワークは使わない。

import unittest

from neo_steps_text import steps_line


# {"責務":{"StepsLineTest":"steps_line の 3 桁区切り表示と不正な型・値の拒否を確かめる"}}
class StepsLineTest(unittest.TestCase):
    # 正常: 1 万以上は 3 桁区切りになり「歩」が付く
    def test_thousands_separator(self):
        self.assertEqual(steps_line(12000), "12,000 歩")

    # 正常: 0 と 3 桁未満はそのまま表示される
    def test_zero_and_small(self):
        self.assertEqual(steps_line(0), "0 歩")
        self.assertEqual(steps_line(999), "999 歩")

    # 拒否: 負の値は ValueError
    def test_negative_rejected(self):
        with self.assertRaises(ValueError):
            steps_line(-1)

    # 拒否: bool・float・文字列は TypeError
    def test_non_int_rejected(self):
        with self.assertRaises(TypeError):
            steps_line(True)
        with self.assertRaises(TypeError):
            steps_line(1.5)
        with self.assertRaises(TypeError):
            steps_line("100")


if __name__ == "__main__":
    unittest.main()
