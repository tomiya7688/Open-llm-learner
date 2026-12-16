# bmi_calc（U4502）の試験。標準ライブラリの unittest だけを使う。
# {"責務":{"module":"身長と体重から BMI と区分を求める関数の計算結果と拒否する入力を試験する"}}
import unittest

from bmi_calc import bmi_value


class BmiValueTest(unittest.TestCase):
    # {"責務":{"BmiValueTest":"bmi_value の計算結果、区分、拒否する入力を試験する"}}

    # 試験名: 身長 0 以下は ValueError にする
    def test_rejects_height_zero_or_less(self):
        with self.assertRaises(ValueError):
            bmi_value(0, 60)
        with self.assertRaises(ValueError):
            bmi_value(-170, 60)

    # 身長 170 cm、体重 65 kg は BMI 22.5（小数第一位）で普通体重
    def test_normal_weight_value(self):
        result = bmi_value(170, 65)
        self.assertEqual(result, {"BMI": 22.5, "区分": "普通体重"})

    # 区分の境界（18.5、25、30）で正しく区分が変わる
    def test_category_boundaries(self):
        # 身長 100 cm のとき、体重 18.5 kg で BMI 18.5 になる
        self.assertEqual(bmi_value(100, 18.5)["区分"], "普通体重")
        self.assertEqual(bmi_value(100, 18.4)["区分"], "低体重")
        self.assertEqual(bmi_value(100, 25)["区分"], "肥満（1 度）")
        self.assertEqual(bmi_value(100, 30)["区分"], "肥満（2 度以上）")

    # 体重が 0 以下や数値でない時は拒否する
    def test_rejects_bad_weight(self):
        with self.assertRaises(ValueError):
            bmi_value(170, 0)
        with self.assertRaises(ValueError):
            bmi_value(170, "65")
