# detergent_amount（U4613）の試験。標準ライブラリの unittest だけを使う。
# {"責務":{"module":"洗剤の量の計算と拒否する入力を試験する"}}
import unittest

from detergent_amount import detergent_ml


class DetergentAmountTest(unittest.TestCase):
    # {"責務":{"DetergentAmountTest":"detergent_ml の計算結果と拒否する入力を試験する"}}

    # 試験名: 水の量と濃度を掛けて返す
    def test_multiplies_water_and_concentration(self):
        # 五リットルに濃度二・五 ml/L を掛けると 12.5 ml
        self.assertEqual(detergent_ml(5, 2.5), 12.5)
        self.assertEqual(detergent_ml(0, 2.5), 0.0)

    # 濃度は既定値を持たないので、省略すると例外になる
    def test_concentration_has_no_default(self):
        with self.assertRaises(TypeError):
            detergent_ml(5)

    # 負の量や数値でない値は拒否する
    def test_rejects_invalid_inputs(self):
        with self.assertRaises(ValueError):
            detergent_ml(-1, 2.5)
        with self.assertRaises(ValueError):
            detergent_ml(5, -2.5)
        with self.assertRaises(ValueError):
            detergent_ml("5", 2.5)
        with self.assertRaises(ValueError):
            detergent_ml(5, True)
