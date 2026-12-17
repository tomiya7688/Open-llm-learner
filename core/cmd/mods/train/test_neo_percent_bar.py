# neo_percent_bar の試験。標準ライブラリの unittest だけを使う。
# {"責務":{"module":"棒の長さ・四捨五入・範囲外と型違いの拒否を試験する"}}
import unittest

from neo_percent_bar import percent_bar


class PercentBarTest(unittest.TestCase):
    # {"責務":{"PercentBarTest":"percent_bar の棒の表記と拒否する入力を試験する"}}

    # 試験名: 割合に応じた # の数で棒を作り、長さは width になる
    def test_bar_length_matches_width(self):
        self.assertEqual(percent_bar(40, 10), "[####------]")
        self.assertEqual(percent_bar(0, 4), "[----]")
        self.assertEqual(percent_bar(100, 4), "[####]")
        self.assertEqual(len(percent_bar(33.3, 7)), 9)

    # 試験名: # の数は小数第 1 位で四捨五入し、0.5 は切り上げる
    def test_rounds_half_up(self):
        self.assertEqual(percent_bar(25, 10), "[###-------]")
        self.assertEqual(percent_bar(12.4, 10), "[#---------]")
        self.assertEqual(percent_bar(15, 10), "[##--------]")

    # 試験名: 範囲外・非有限の割合は ValueError になる
    def test_out_of_range_percent_is_rejected(self):
        with self.assertRaises(ValueError):
            percent_bar(101, 10)
        with self.assertRaises(ValueError):
            percent_bar(-0.1, 10)
        with self.assertRaises(ValueError):
            percent_bar(float("nan"), 10)

    # 試験名: 型違い・bool・width の範囲外を拒否する
    def test_bad_types_and_width_are_rejected(self):
        with self.assertRaises(TypeError):
            percent_bar("50", 10)
        with self.assertRaises(TypeError):
            percent_bar(True, 10)
        with self.assertRaises(TypeError):
            percent_bar(50, True)
        with self.assertRaises(ValueError):
            percent_bar(50, 0)


if __name__ == "__main__":
    unittest.main()
