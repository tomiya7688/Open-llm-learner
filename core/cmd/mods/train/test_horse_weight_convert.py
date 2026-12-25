# 馬の体重の単位換算（P927）の試験。標準ライブラリの unittest だけを使う。
# 正しい例・往復・0・負の値・bool・未知の単位・型の誤りを確かめる。
import unittest
from decimal import Decimal

from horse_weight_convert import convert, kan_to_kg, kg_to_kan, kg_to_lb, lb_to_kg


class HorseWeightConvertTest(unittest.TestCase):
    # {"責務":"既知の換算値（1 貫・1 lb）が正しいことを確かめる",
    #  "処理":["3.75 kg が 1.000 貫になるか確かめる","0.45359237 kg が 1.000 lb になるか確かめる","1 貫が 3.750 kg、1 lb が 0.454 kg になるか確かめる"],
    #  "引数":{},"戻り値":"なし","エラー":"不一致なら AssertionError"}
    def test_known_values(self):
        self.assertEqual(kg_to_kan(3.75), "1.000")
        self.assertEqual(kg_to_lb(Decimal("0.45359237")), "1.000")
        self.assertEqual(kan_to_kg(1), "3.750")
        self.assertEqual(lb_to_kg(1), "0.454")

    # {"責務":"kg・貫・ポンドの往復で元の値に戻ることを確かめる",
    #  "処理":["kg→貫→kg で 7.5 kg に戻るか確かめる","kg→lb→kg で 60 kg に近い値に戻るか確かめる","convert の往復を確かめる"],
    #  "引数":{},"戻り値":"なし","エラー":"不一致なら AssertionError"}
    def test_round_trip(self):
        self.assertEqual(kan_to_kg(Decimal(kg_to_kan(7.5))), "7.500")
        self.assertEqual(lb_to_kg(Decimal(kg_to_lb(Decimal("500")))), "500.000")
        self.assertEqual(convert(Decimal(convert(12, "kg", "lb")), "lb", "kg"), "12.000")

    # {"責務":"0 は全ての単位で 0.000 になることを確かめる",
    #  "処理":["各関数に 0 を渡す","負の 0 相当（-0.0）も 0.000 になるか確かめる"],
    #  "引数":{},"戻り値":"なし","エラー":"不一致なら AssertionError"}
    def test_zero(self):
        self.assertEqual(kg_to_kan(0), "0.000")
        self.assertEqual(kan_to_kg(0), "0.000")
        self.assertEqual(kg_to_lb(0.0), "0.000")
        self.assertEqual(lb_to_kg(0), "0.000")
        self.assertEqual(convert(-0.0, "kg", "lb"), "0.000")

    # {"責務":"小数第3位の丸め（ROUND_HALF_UP）を確かめる",
    #  "処理":["1 kg を lb にして 2.204622… が 2.205 になるか確かめる","0.0005 相当の境界が切り上がるか確かめる"],
    #  "引数":{},"戻り値":"なし","エラー":"不一致なら AssertionError"}
    def test_rounding_half_up(self):
        self.assertEqual(kg_to_lb(1), "2.205")
        self.assertEqual(convert(Decimal("0.0005"), "kg", "kg"), "0.001")

    # {"責務":"負の値を ValueError で拒否することを確かめる",
    #  "処理":["負の kg・貫・lb・convert の値で ValueError が出るか確かめる"],
    #  "引数":{},"戻り値":"なし","エラー":"例外が出なければ AssertionError"}
    def test_negative_is_rejected(self):
        with self.assertRaises(ValueError):
            kg_to_kan(-1)
        with self.assertRaises(ValueError):
            kan_to_kg(-0.5)
        with self.assertRaises(ValueError):
            lb_to_kg(-2)
        with self.assertRaises(ValueError):
            convert(-3, "kg", "lb")

    # {"責務":"bool を ValueError で拒否することを確かめる",
    #  "処理":["True・False を各関数に渡して ValueError が出るか確かめる"],
    #  "引数":{},"戻り値":"なし","エラー":"例外が出なければ AssertionError"}
    def test_bool_is_rejected(self):
        with self.assertRaises(ValueError):
            kg_to_kan(True)
        with self.assertRaises(ValueError):
            convert(False, "kg", "lb")

    # {"責務":"未知の単位を ValueError で拒否することを確かめる",
    #  "処理":["未知の単位名で ValueError が出るか確かめる","大文字の単位名も拒否されるか確かめる"],
    #  "引数":{},"戻り値":"なし","エラー":"例外が出なければ AssertionError"}
    def test_unknown_unit_is_rejected(self):
        with self.assertRaises(ValueError):
            convert(1, "g", "kg")
        with self.assertRaises(ValueError):
            convert(1, "kg", "pound")
        with self.assertRaises(ValueError):
            convert(1, "KG", "lb")

    # {"責務":"数でない値（文字列・None・NaN・無限大）を ValueError で拒否することを確かめる",
    #  "処理":["文字列・None を渡して ValueError が出るか確かめる","NaN と inf を渡して ValueError が出るか確かめる"],
    #  "引数":{},"戻り値":"なし","エラー":"例外が出なければ AssertionError"}
    def test_wrong_type_is_rejected(self):
        with self.assertRaises(ValueError):
            kg_to_kan("3.75")
        with self.assertRaises(ValueError):
            kg_to_lb(None)
        with self.assertRaises(ValueError):
            kan_to_kg(float("nan"))
        with self.assertRaises(ValueError):
            lb_to_kg(float("inf"))


if __name__ == "__main__":
    unittest.main()
