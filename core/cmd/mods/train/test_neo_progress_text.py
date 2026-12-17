# neo_progress_text の試験。正常な進捗の文字列、百分率の丸め、範囲外や型違いの拒否を確かめる。標準ライブラリ unittest のみ。ネットワークは使わない。

import unittest

from neo_progress_text import progress_line


# {"責務":{"ProgressLineTest":"progress_line の日本語の一行、百分率の丸め、範囲外と型違いの拒否を確かめる"},
#  "処理":["百分率と歩数が入った一行を確かめる","0 歩と全歩数の境界を確かめる","小数第 1 位の四捨五入を確かめる","範囲外・0 以下の全歩数・bool・型違いを拒否するか確かめる"]}
class ProgressLineTest(unittest.TestCase):
    # 正常: 300/800 は「進捗 37.5%（300/800）」
    def test_example_from_spec(self):
        self.assertEqual(progress_line(300, 800), "進捗 37.5%（300/800）")

    # 正常: 完了 0 は「0.0%」、全歩数完了は「100.0%」
    def test_zero_and_complete(self):
        self.assertEqual(progress_line(0, 5), "進捗 0.0%（0/5）")
        self.assertEqual(progress_line(5, 5), "進捗 100.0%（5/5）")

    # 正常: 小数第 1 位は四捨五入し、ちょうど半分は切り上げる（1/16 = 6.25% は 6.3%）
    def test_rounding_half_up(self):
        self.assertEqual(progress_line(1, 3), "進捗 33.3%（1/3）")
        self.assertEqual(progress_line(1, 16), "進捗 6.3%（1/16）")

    # 拒否: 完了が負の時と全歩数を超える時は ValueError
    def test_out_of_range_rejected(self):
        with self.assertRaises(ValueError):
            progress_line(-1, 5)
        with self.assertRaises(ValueError):
            progress_line(6, 5)

    # 拒否: 全歩数が 0 の時は ValueError
    def test_total_below_one_rejected(self):
        with self.assertRaises(ValueError):
            progress_line(0, 0)

    # 拒否: bool・str・float は整数でないので TypeError
    def test_type_errors(self):
        with self.assertRaises(TypeError):
            progress_line(True, 5)
        with self.assertRaises(TypeError):
            progress_line(1, "5")
        with self.assertRaises(TypeError):
            progress_line(1.0, 5)


if __name__ == "__main__":
    unittest.main()
