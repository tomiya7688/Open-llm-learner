# soap_lye_amount（U5215）の試験。標準ライブラリの unittest だけを使う。
# {"責務":{"module":"石けんの苛性ソーダ量を求める関数の計算結果と拒否する入力を試験する"}}
import unittest

from soap_lye_amount import SAFETY_NOTE, soap_lye_amount


class SoapLyeAmountTest(unittest.TestCase):
    # {"責務":{"SoapLyeAmountTest":"soap_lye_amount の計算、単位、注意、拒否する入力を試験する"}}

    # 試験名: 油の種類ごとの鹸化価に油の重さを掛けて整数グラムにする
    def test_multiplies_saponification_value(self):
        # オリーブ 100 グラムは 13.4 で 13 グラム
        self.assertEqual(soap_lye_amount("オリーブ", 100)["グラム"], 13)
        # ココナッツ 100 グラムは 17.8 で 18 グラム
        self.assertEqual(soap_lye_amount("ココナッツ", 100)["グラム"], 18)
        # 米ぬか 100 グラムは 12.8 で 13 グラム
        self.assertEqual(soap_lye_amount("米ぬか", 100)["グラム"], 13)

    # 試験名: 結果に手袋と換気の注意を必ず含める
    def test_always_includes_safety_note(self):
        self.assertEqual(soap_lye_amount("オリーブ", 100)["注意"], SAFETY_NOTE)
        self.assertIn("手袋", SAFETY_NOTE)
        self.assertIn("換気", SAFETY_NOTE)

    # 試験名: 結果の単位と表示の形（辞書）を確かめる
    def test_returns_unit_and_shape(self):
        self.assertEqual(
            soap_lye_amount("ココナッツ", 100),
            {"グラム": 18, "単位": "グラム", "注意": SAFETY_NOTE},
        )

    # 試験名: 未知の油の種類は ValueError にする
    def test_rejects_unknown_oil(self):
        with self.assertRaises(ValueError):
            soap_lye_amount("菜種", 100)

    # 試験名: 油の重さが 0 以下の時は ValueError にする
    def test_rejects_zero_or_negative_weight(self):
        with self.assertRaises(ValueError):
            soap_lye_amount("オリーブ", 0)
        with self.assertRaises(ValueError):
            soap_lye_amount("オリーブ", -50)

    # 試験名: 数値でない油の重さや有限でない重さは ValueError にする
    def test_rejects_non_numeric_and_non_finite_weight(self):
        with self.assertRaises(ValueError):
            soap_lye_amount("オリーブ", "100")
        with self.assertRaises(ValueError):
            soap_lye_amount("オリーブ", True)
        with self.assertRaises(ValueError):
            soap_lye_amount("オリーブ", float("inf"))


if __name__ == "__main__":
    unittest.main()
