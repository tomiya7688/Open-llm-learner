# salt_equivalent（U4614）の試験。標準ライブラリの unittest だけを使う。
# {"責務":{"module":"食塩相当量の計算と拒否する入力を試験する"}}
import unittest

from salt_equivalent import salt_equiv_g


class SaltEquivalentTest(unittest.TestCase):
    # {"責務":{"SaltEquivalentTest":"salt_equiv_g の計算結果と拒否する入力を試験する"}}

    # 試験名: 量に割合を掛け、百で割る
    def test_multiplies_amount_by_percent_and_divides_by_hundred(self):
        # 百 ml の十三 % は 13.0 g、五十 ml の十五・五 % は 7.75 g で小数第一位に丸めて 7.8 g
        self.assertEqual(salt_equiv_g(100, 13), 13.0)
        self.assertEqual(salt_equiv_g(50, 15.5), 7.8)
        self.assertEqual(salt_equiv_g(100, 0), 0.0)

    # 割合が 0 から 100 の外の時は拒否する
    def test_rejects_percent_out_of_range(self):
        with self.assertRaises(ValueError):
            salt_equiv_g(100, -1)
        with self.assertRaises(ValueError):
            salt_equiv_g(100, 100.5)

    # 負の量や数値でない割合は拒否する
    def test_rejects_invalid_inputs(self):
        with self.assertRaises(ValueError):
            salt_equiv_g(-100, 13)
        with self.assertRaises(ValueError):
            salt_equiv_g(100, "13")
        with self.assertRaises(ValueError):
            salt_equiv_g(100, False)
