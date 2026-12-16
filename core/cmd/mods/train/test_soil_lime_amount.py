# soil_lime_amount（U5013）の試験。標準ライブラリの unittest だけを使う。
# {"責務":{"module":"石灰の量の計算、酸度の差の上限、入力の検査を試験する"}}
import unittest

from soil_lime_amount import soil_lime_amount


class SoilLimeAmountTest(unittest.TestCase):
    # {"責務":{"SoilLimeAmountTest":"soil_lime_amount の計算結果と拒否する入力を試験する"}}

    # 試験名: 酸度の差一に対して、面積一平方メートルあたり 0.15 キログラムを撒く
    def test_difference_of_one(self):
        # 面積 100、酸度 5.5 から目標 6.5 へ。差 1 なので 100 × 0.15 = 15.0
        result = soil_lime_amount(100, 5.5)
        self.assertEqual(result, {"石灰の量(kg)": 15.0})

    # 試験名: 酸度の差は二までで頭打ちになる
    def test_difference_is_capped_at_two(self):
        # 差 2.5 は上限 2.0 で抑えられ、100 × 0.15 × 2 = 30.0
        result = soil_lime_amount(100, 4.0)
        self.assertEqual(result, {"石灰の量(kg)": 30.0})

    # 試験名: 酸度が目標以上の時は石灰を撒かず 0 を返す
    def test_no_lime_when_already_at_or_above_target(self):
        self.assertEqual(soil_lime_amount(100, 7.0), {"石灰の量(kg)": 0.0})
        self.assertEqual(soil_lime_amount(100, 6.5), {"石灰の量(kg)": 0.0})

    # 試験名: 目標の酸度を指定した時は、その目標を使う
    def test_custom_target(self):
        # 面積 40、酸度 6.0 から目標 6.5 へ。差 0.5 で 40 × 0.075 = 3.0
        self.assertEqual(soil_lime_amount(40, 6.0), {"石灰の量(kg)": 3.0})
        self.assertEqual(soil_lime_amount(40, 6.0, 6.0), {"石灰の量(kg)": 0.0})

    # 試験名: 結果の単位（キログラム）と値の型、小数第一位の形を確かめる
    def test_unit_key_and_one_decimal(self):
        result = soil_lime_amount(33, 5.0)
        self.assertEqual(list(result.keys()), ["石灰の量(kg)"])
        self.assertIsInstance(result["石灰の量(kg)"], float)
        self.assertEqual(round(result["石灰の量(kg)"], 1), result["石灰の量(kg)"])

    # 試験名: 面積が 0 以下、上限超え、または数値でない時は拒否する
    def test_rejects_bad_area(self):
        for bad in [0, -5, 100001, "100", True, float("nan")]:
            with self.assertRaises(ValueError):
                soil_lime_amount(bad, 5.5)

    # 試験名: 酸度が範囲外、または数値でない時は拒否する
    def test_rejects_bad_ph(self):
        for bad in [-1, 15, "5.5", None]:
            with self.assertRaises(ValueError):
                soil_lime_amount(100, bad)
        with self.assertRaises(ValueError):
            soil_lime_amount(100, 5.5, 15)


if __name__ == "__main__":
    unittest.main()
