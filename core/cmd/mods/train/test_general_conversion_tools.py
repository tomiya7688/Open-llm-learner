# 一般換算（U2318）の試験。標準ライブラリの unittest だけを使う。
# {"責務":{"module":"比重・番手・面積の換算結果、丸め、不正な入力の拒否を確かめる"},
#  "処理":["比重による質量と体積の結果と往復を確かめる","小数第2位の丸めを確かめる","番手の換算（デニール・テックス・綿番手）を確かめる","面積の単位の換算と未知の単位を確かめる","負・ゼロ・数でない値が ValueError になることを確かめる"],
#  "引数":{},"戻り値":{},"副作用":{"ファイル":"なし","ネットワーク":"なし"}}
import unittest
from decimal import Decimal

import general_conversion_tools as gc

# 面積の試験で使う係数（1 単位あたりの m²）。利用者が入力する値の例
AREA_FACTORS = {"m2": 1, "a": 100, "ha": 10000, "tsubo": Decimal("3.305785")}


# {"責務":{"GeneralConversionToolsTest":"general_conversion_tools の関数の結果と拒否の動作を検査する unittest の試験群"}}
class GeneralConversionToolsTest(unittest.TestCase):

    # {"責務":{"test_density_to_mass_basic":"体積と比重から質量と表示文が正しく求まることを確かめる"}}
    def test_density_to_mass_basic(self):
        r = gc.density_to_mass(2, "2.5")
        self.assertEqual(r["kg"], Decimal("5.00"))
        self.assertEqual(r["display"], "5.00 kg")

    # {"責務":{"test_mass_to_volume_basic":"質量と比重から体積と表示文が正しく求まることを確かめる"}}
    def test_mass_to_volume_basic(self):
        r = gc.mass_to_volume(5, 2.5)
        self.assertEqual(r["l"], Decimal("2.00"))
        self.assertEqual(r["display"], "2.00 L")

    # {"責務":{"test_density_round_trip":"体積→質量→体積の往復で元の値に戻ることを確かめる"}}
    def test_density_round_trip(self):
        kg = gc.density_to_mass(4, "1.25")["kg"]
        back = gc.mass_to_volume(kg, "1.25")["l"]
        self.assertEqual(back, Decimal("4.00"))

    # {"責務":{"test_mass_rounding_half_up":"質量が小数第2位の五で切り上がることを確かめる"}}
    def test_mass_rounding_half_up(self):
        # 0.125 × 1 = 0.125 なので ROUND_HALF_UP で 0.13
        self.assertEqual(gc.density_to_mass("0.125", 1)["kg"], Decimal("0.13"))
        # 0.124 は切り捨て相当（0.12）
        self.assertEqual(gc.density_to_mass("0.124", 1)["kg"], Decimal("0.12"))

    # {"責務":{"test_denier_tex_round_trip":"デニールとテックスの相互換算が往復で戻ることを確かめる"}}
    def test_denier_tex_round_trip(self):
        # 1 デニール = 1/9 テックス、9 デニール = 1 テックス
        self.assertEqual(gc.denier_to_tex(9), Decimal("1"))
        self.assertEqual(gc.tex_to_denier(1), Decimal("9"))
        self.assertEqual(gc.tex_to_denier(gc.denier_to_tex(45)), Decimal("45"))

    # {"責務":{"test_cotton_count_to_tex":"英式綿番手からテックスを求め、小数第2位で丸めることを確かめる"}}
    def test_cotton_count_to_tex(self):
        # 590.5 / 20 = 29.525 → ROUND_HALF_UP で 29.53
        self.assertEqual(gc.cotton_count_to_tex(20), Decimal("29.53"))
        # 590.5 / 1 = 590.5（既知の定数の確認）
        self.assertEqual(gc.cotton_count_to_tex(1), Decimal("590.50"))

    # {"責務":{"test_area_convert_round_trip":"面積の単位の換算と往復を確かめる"}}
    def test_area_convert_round_trip(self):
        # 1 ha = 100 a = 10000 m²
        self.assertEqual(gc.area_convert(1, "ha", "a", AREA_FACTORS), Decimal("100"))
        self.assertEqual(gc.area_convert(1, "ha", "m2", AREA_FACTORS), Decimal("10000"))
        back = gc.area_convert(gc.area_convert(7, "a", "ha", AREA_FACTORS), "ha", "a", AREA_FACTORS)
        self.assertEqual(back, Decimal("7"))

    # {"責務":{"test_negative_and_zero_raise":"負・ゼロの値が ValueError になることを確かめる"}}
    def test_negative_and_zero_raise(self):
        with self.assertRaises(ValueError):
            gc.density_to_mass(0, 1)
        with self.assertRaises(ValueError):
            gc.density_to_mass(-1, 1)
        with self.assertRaises(ValueError):
            gc.mass_to_volume(5, 0)
        with self.assertRaises(ValueError):
            gc.denier_to_tex(-9)
        with self.assertRaises(ValueError):
            gc.tex_to_denier(0)
        with self.assertRaises(ValueError):
            gc.cotton_count_to_tex(-20)
        with self.assertRaises(ValueError):
            gc.area_convert(0, "ha", "a", AREA_FACTORS)
        with self.assertRaises(ValueError):
            gc.area_convert(1, "ha", "a", {"ha": 10000, "a": -100})

    # {"責務":{"test_invalid_values_raise":"数でない値・bool・inf・nan が ValueError になることを確かめる"}}
    def test_invalid_values_raise(self):
        for bad in (True, "abc", float("inf"), float("nan"), None):
            with self.assertRaises(ValueError):
                gc.density_to_mass(bad, 1)
        with self.assertRaises(ValueError):
            gc.denier_to_tex(float("inf"))

    # {"責務":{"test_unknown_unit_raises":"辞書に無い単位が ValueError になることを確かめる"}}
    def test_unknown_unit_raises(self):
        with self.assertRaises(ValueError):
            gc.area_convert(1, "坪", "m2", AREA_FACTORS)
        with self.assertRaises(ValueError):
            gc.area_convert(1, "m2", "反", AREA_FACTORS)
        with self.assertRaises(ValueError):
            gc.area_convert(1, "m2", "m2", {})
        with self.assertRaises(ValueError):
            gc.area_convert(1, "m2", "m2", None)

    # {"責務":{"test_factors_are_not_stored":"換算係数が利用者の辞書から来て、モジュールに表が無いことを確かめる"}}
    def test_factors_are_not_stored(self):
        # 利用者が係数を変えると結果も変わる（表を持たない）
        r = gc.area_convert(2, "x", "y", {"x": 3, "y": 6})
        self.assertEqual(r, Decimal("1"))


if __name__ == "__main__":
    unittest.main()
