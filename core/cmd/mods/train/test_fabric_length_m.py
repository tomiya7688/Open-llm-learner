# fabric_length_m（U5514）の試験。標準ライブラリの unittest だけを使う。
# {"責務":{"module":"布の必要な長さの計算と、拒否する入力を試験する"}}
import unittest

from fabric_length_m import fabric_length_m


class FabricLengthMTest(unittest.TestCase):
    # {"責務":{"FabricLengthMTest":"fabric_length_m の長さの値と拒否する入力を試験する"}}

    # 試験名: (作品 + 縫い代 × 2) × 枚数 ÷ 100 を 0.1 メートル単位で切り上げる
    def test_ceil_to_tenth_of_meter(self):
        # (100 + 2) × 2 ÷ 100 = 2.04 は 2.1 に切り上げる
        self.assertEqual(fabric_length_m(100, 1, 2), 2.1)
        # (50 + 0) × 4 ÷ 100 = 2.0 は切り上げても 2.0 のまま
        self.assertEqual(fabric_length_m(50, 0, 4), 2.0)
        # (41 + 0 × 2) × 3 ÷ 100 = 1.23 は 1.3 に切り上げる
        self.assertEqual(fabric_length_m(41, 0, 3), 1.3)
        # (30 + 1.5 × 2) × 3 ÷ 100 = 0.99 は 1.0 に切り上げる（小数の縫い代も扱う）
        self.assertEqual(fabric_length_m(30, 1.5, 3), 1.0)

    # 試験名: 範囲外・負の値・整数でない枚数は ValueError
    def test_out_of_range_or_invalid_raises(self):
        # 作品の長さが 0 と上限超え
        with self.assertRaises(ValueError):
            fabric_length_m(0, 1, 1)
        with self.assertRaises(ValueError):
            fabric_length_m(301, 1, 1)
        # 縫い代が負と上限超え
        with self.assertRaises(ValueError):
            fabric_length_m(100, -1, 1)
        with self.assertRaises(ValueError):
            fabric_length_m(100, 6, 1)
        # 枚数が 0 と小数
        with self.assertRaises(ValueError):
            fabric_length_m(100, 1, 0)
        with self.assertRaises(ValueError):
            fabric_length_m(100, 1, 2.5)

    # 試験名: 結果は実数（メートル）で、小数第一位までの値になる
    def test_result_is_float_meters_with_one_decimal(self):
        # 戻り値の型は float で、表示は小数第一位まで
        # (120 + 2 × 2) × 5 ÷ 100 = 6.2 m
        meters = fabric_length_m(120, 2, 5)
        self.assertIsInstance(meters, float)
        self.assertEqual(round(meters, 1), meters)
        self.assertEqual(meters, 6.2)


if __name__ == "__main__":
    unittest.main()
