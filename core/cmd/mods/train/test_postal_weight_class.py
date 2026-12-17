# postal_weight_class（U5520）の試験。標準ライブラリの unittest だけを使う。
# {"責務":{"module":"区分の選択、区分の境目、範囲外の入力の拒否、結果の型と表示を試験する"}}
import unittest

from postal_weight_class import postal_weight_class


class PostalWeightClassTest(unittest.TestCase):
    # {"責務":{"PostalWeightClassTest":"postal_weight_class の区分と拒否する入力を試験する"}}

    # 試験名: 代表的な重さで区分の「○グラム以下」を確かめる
    def test_representative_values(self):
        # 区分の間の値は、次に大きい上限の区分になる
        self.assertEqual(postal_weight_class(30), "50グラム以下")
        self.assertEqual(postal_weight_class(120), "150グラム以下")
        self.assertEqual(postal_weight_class(400), "500グラム以下")
        # 最も大きい区分の上限
        self.assertEqual(postal_weight_class(1000), "1000グラム以下")

    # 試験名: 区分の境目は上限ちょうどがその区分に入る
    def test_boundary_belongs_to_lower_class(self):
        # 25 グラムちょうどは 25 グラムの区分、26 グラムは次の区分
        self.assertEqual(postal_weight_class(25), "25グラム以下")
        self.assertEqual(postal_weight_class(26), "50グラム以下")
        # 250 グラムちょうどは 250 グラム、251 グラムは 500 グラム
        self.assertEqual(postal_weight_class(250), "250グラム以下")
        self.assertEqual(postal_weight_class(251), "500グラム以下")
        # 0 グラムは最も小さい区分（判断: 0 は受け付け、25 グラムの区分）
        self.assertEqual(postal_weight_class(0), "25グラム以下")

    # 試験名: 負の値や範囲外の入力は ValueError
    def test_rejects_negative_and_out_of_range(self):
        # 負の重さは拒否する
        with self.assertRaises(ValueError):
            postal_weight_class(-1)
        # 1000 グラムを超える荷物は拒否する
        with self.assertRaises(ValueError):
            postal_weight_class(1001)
        # 整数でない値と bool は拒否する
        with self.assertRaises(ValueError):
            postal_weight_class(25.0)
        with self.assertRaises(ValueError):
            postal_weight_class(True)

    # 試験名: 結果は「○グラム以下」の str
    def test_result_is_class_string(self):
        result = postal_weight_class(100)
        # 結果の型は str
        self.assertIsInstance(result, str)
        # 表示の形は「100グラム以下」（単位を含む）
        self.assertEqual(result, "100グラム以下")
        self.assertTrue(result.endswith("グラム以下"))


if __name__ == "__main__":
    unittest.main()
