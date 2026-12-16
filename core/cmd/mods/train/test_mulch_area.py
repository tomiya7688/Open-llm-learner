# mulch_area（U4820）の試験。標準ライブラリの unittest だけを使う。
# {"責務":{"module":"敷き藁の面積と束の数の計算、切り上げ、拒否する入力を試験する"}}
import unittest

from mulch_area import mulch_area


class MulchAreaTest(unittest.TestCase):
    # {"責務":{"MulchAreaTest":"mulch_area の面積・束の数と拒否する入力を試験する"}}

    # 試験名: 面積を平方メートルで返す
    def test_returns_area_in_square_meters(self):
        # 2 メートル × 1.5 メートルは 3.0 平方メートル
        self.assertEqual(mulch_area(2, 1.5)["面積"], 3.0)

    # 試験名: 束の数は 0.5 平方メートルごとに切り上げる
    def test_bundles_round_up_per_half_square_meter(self):
        # 3 平方メートルは 6 束ちょうど
        self.assertEqual(mulch_area(2, 1.5)["束の数"], 6)
        # 0.5 平方メートルちょうどは 1 束
        self.assertEqual(mulch_area(0.5, 1)["束の数"], 1)
        # 0.51 平方メートルは 0.5 を超えるので 2 束
        self.assertEqual(mulch_area(0.51, 1)["束の数"], 2)

    # 試験名: 寸法が 0 以下、または数値でない時は拒否する
    def test_rejects_non_positive_or_invalid_dimensions(self):
        with self.assertRaises(ValueError):
            mulch_area(0, 1)
        with self.assertRaises(ValueError):
            mulch_area(1, -2)
        with self.assertRaises(ValueError):
            mulch_area("1", 2)
