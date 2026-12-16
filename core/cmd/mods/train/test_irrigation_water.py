# irrigation_water（U4717）の試験。標準ライブラリの unittest だけを使う。
# {"責務":{"module":"灌水量の見積もりの計算結果と拒否する入力を試験する"}}
import unittest

from irrigation_water import irrigation_liters


class IrrigationLitersTest(unittest.TestCase):
    # {"責務":{"IrrigationLitersTest":"irrigation_liters の計算結果と拒否する入力を試験する"}}

    # 試験名: 畑の面積と植物の種類から、一回の水やりの量を返す。雨の日は量を減らす
    def test_area_and_plant_give_amount(self):
        # 2 平方メートルの葉物は、晴れの日に 4.0 ずつ掛けて 8.0 リットル
        self.assertEqual(irrigation_liters(2, "葉物", "晴れ"), 8.0)
        # 果菜は基本量が多い
        self.assertEqual(irrigation_liters(2, "果菜", "晴れ"), 10.0)

    # 雨の日は晴れの日より量が少なくなる
    def test_rain_reduces_amount(self):
        sunny = irrigation_liters(10, "根菜", "晴れ")
        rainy = irrigation_liters(10, "根菜", "雨")
        self.assertEqual(sunny, 25.0)
        self.assertEqual(rainy, 12.5)
        self.assertLess(rainy, sunny)

    # 面積が 0 以下、数値でない、または有限でない時は拒否する
    def test_rejects_invalid_area(self):
        with self.assertRaises(ValueError):
            irrigation_liters(0, "葉物", "晴れ")
        with self.assertRaises(ValueError):
            irrigation_liters(-1, "葉物", "晴れ")
        with self.assertRaises(ValueError):
            irrigation_liters("2", "葉物", "晴れ")
        with self.assertRaises(ValueError):
            irrigation_liters(float("nan"), "葉物", "晴れ")

    # 表にない植物の種類や天気は拒否する
    def test_rejects_unknown_plant_or_weather(self):
        with self.assertRaises(ValueError):
            irrigation_liters(2, "木", "晴れ")
        with self.assertRaises(ValueError):
            irrigation_liters(2, "葉物", "雪")


if __name__ == "__main__":
    unittest.main()
