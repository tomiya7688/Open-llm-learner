# tempo_bars（U4405）の試験。標準ライブラリの unittest だけを使う。
# {"責務":{"module":"テンポと小節数から秒を求める計算と、入力の検査を試験する"}}
import unittest

from tempo_bars import bars_to_seconds


class BarsToSecondsTest(unittest.TestCase):
    # {"責務":{"BarsToSecondsTest":"bars_to_seconds の秒の計算と拒否する入力を試験する"}}

    # 試験名: テンポ 120 で四分の四拍子を四小節なら 8 秒
    def test_120bpm_four_four_four_bars(self):
        self.assertAlmostEqual(bars_to_seconds(120, 4, 4), 8.0)

    # 小節数が 0 なら 0 秒
    def test_zero_bars_is_zero_seconds(self):
        self.assertAlmostEqual(bars_to_seconds(120, 4, 0), 0.0)

    # 四分の三拍子を一小節なら、テンポ 60 で 3 秒
    def test_three_four_one_bar_at_60bpm(self):
        self.assertAlmostEqual(bars_to_seconds(60, 3, 1), 3.0)

    # テンポが 0 以下、数でない、または拍子や小節数が不正な時は拒否する
    def test_rejects_bad_inputs(self):
        with self.assertRaises(ValueError):
            bars_to_seconds(0, 4, 4)
        with self.assertRaises(ValueError):
            bars_to_seconds(-120, 4, 4)
        with self.assertRaises(ValueError):
            bars_to_seconds("120", 4, 4)
        with self.assertRaises(ValueError):
            bars_to_seconds(120, 0, 4)
        with self.assertRaises(ValueError):
            bars_to_seconds(120, 4, -1)
        with self.assertRaises(ValueError):
            bars_to_seconds(120, 4, 2.0)


if __name__ == "__main__":
    unittest.main()
