# knit_length（U4510）の試験。標準ライブラリの unittest だけを使う。
# {"責務":{"module":"目数と段数から編み地の長さを求める計算と、不正な入力の拒否を試験する"}}
import unittest

from knit_length import knit_length_cm


class KnitLengthCmTest(unittest.TestCase):
    # {"責務":{"KnitLengthCmTest":"knit_length_cm の計算結果と拒否する入力を試験する"}}

    # 試験名: 目数に幅を掛けて長さを出す
    def test_stitches_times_width_is_length(self):
        # 20 目 x 0.5cm = 10cm が長さ、12 段 x 0.4cm = 4.8cm が高さ
        result = knit_length_cm(20, 12, 0.5, 0.4)
        self.assertEqual(result["長さ"], 10.0)
        self.assertAlmostEqual(result["高さ"], 4.8)

    # 目数と段数は 1 以上の整数だけを受け付ける
    def test_rejects_invalid_counts(self):
        with self.assertRaises(ValueError):
            knit_length_cm(0, 12, 0.5, 0.4)
        with self.assertRaises(ValueError):
            knit_length_cm(20, 1.5, 0.5, 0.4)
        with self.assertRaises(ValueError):
            knit_length_cm(True, 12, 0.5, 0.4)

    # 編み目の寸法が 0 以下なら拒否する
    def test_rejects_non_positive_size(self):
        with self.assertRaises(ValueError):
            knit_length_cm(20, 12, 0, 0.4)
        with self.assertRaises(ValueError):
            knit_length_cm(20, 12, 0.5, -0.4)

    # 数値でない寸法は拒否する
    def test_rejects_non_numeric_size(self):
        with self.assertRaises(ValueError):
            knit_length_cm(20, 12, "0.5", 0.4)


if __name__ == "__main__":
    unittest.main()
