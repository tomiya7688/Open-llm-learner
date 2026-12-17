# grass_seed_grams（U5307）の試験。標準ライブラリの unittest だけを使う。
# {"責務":{"module":"芝の種の量の計算、拒否する入力、結果の単位と表示を試験する"}}
import unittest

from grass_seed_grams import grass_seed_grams


class GrassSeedGramsTest(unittest.TestCase):
    # {"責務":{"GrassSeedGramsTest":"grass_seed_grams の計算結果、拒否する入力、結果の単位と表示を試験する"}}

    # 試験名: 面積に種類ごとの量を掛けて切り上げる
    def test_multiplies_area_by_kind_and_rounds_up(self):
        # 一般は 1 平方メートルあたり 35 グラム
        self.assertEqual(grass_seed_grams(10, "一般")["grams"], 350)
        # 日陰は 1 平方メートルあたり 40 グラム
        self.assertEqual(grass_seed_grams(10, "日陰")["grams"], 400)
        # 12.5 × 35 = 437.5 は切り上げて 438
        self.assertEqual(grass_seed_grams(12.5, "一般")["grams"], 438)
        # 0.2 × 35 = 7 は、浮動小数点の誤差で 8 にならない
        self.assertEqual(grass_seed_grams(0.2, "一般")["grams"], 7)

    # 試験名: 面積が範囲外、種類が不明、数値でない入力は ValueError
    def test_rejects_out_of_range_and_unknown_kind(self):
        with self.assertRaises(ValueError):
            grass_seed_grams(-1, "一般")
        with self.assertRaises(ValueError):
            grass_seed_grams(0, "一般")
        with self.assertRaises(ValueError):
            grass_seed_grams(1000.5, "一般")
        with self.assertRaises(ValueError):
            grass_seed_grams(10, "特別")
        with self.assertRaises(ValueError):
            grass_seed_grams(10, None)
        with self.assertRaises(ValueError):
            grass_seed_grams(True, "一般")

    # 試験名: 面積の上限は受け付け、結果は単位（グラム）の整数と表示の形で返す
    def test_upper_bound_and_result_form(self):
        # 面積 1000 平方メートルの上限は受け付ける（1000 × 40 = 40000）
        result = grass_seed_grams(1000, "日陰")
        self.assertEqual(result["grams"], 40000)
        self.assertIsInstance(result["grams"], int)
        self.assertEqual(result["unit"], "グラム")
        self.assertEqual(result["text"], "40000 グラム")


if __name__ == "__main__":
    unittest.main()
