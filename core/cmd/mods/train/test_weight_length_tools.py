# 伝統単位の換算の試験。基準値どおりの換算、往復の一致、小数第3位の丸め、未知の単位・負の値・kind の拒否を確かめる。
# {"責務":{"module":"weight_length_tools の to_metric と from_metric の値・丸め・入力の誤りの拒否を確かめる"},
#  "処理":["単位ごとの換算値を基準値と照らす","換算して戻すと元の値に戻ることを確かめる","0.0225 匁のような半分の桁を ROUND_HALF_UP で丸めるか確かめる","未知の単位・負の値・kind の誤りを ValueError で拒否するか確かめる"]}
import unittest
from decimal import Decimal, ROUND_HALF_UP

import weight_length_tools as wlt


class WeightLengthToolsTest(unittest.TestCase):
    # {"責務":{"test_to_metric_length":"尺・寸・間の換算値と SI 記号を基準値と照らす"},
    #  "処理":["尺 1 と寸 10 が 303.030 mm になるか確かめる","間 1 が 1.818 m になるか確かめる"]}
    def test_to_metric_length(self):
        r = wlt.to_metric("尺", 1)
        self.assertEqual(r["value"], Decimal("303.030"))
        self.assertEqual(r["unit"], "mm")
        self.assertEqual(wlt.to_metric("寸", 10)["value"], Decimal("303.030"))
        r = wlt.to_metric("間", 1)
        self.assertEqual((r["value"], r["unit"]), (Decimal("1.818"), "m"))

    # {"責務":{"test_to_metric_area_volume_mass":"坪・合・升・貫・匁の換算値と SI 記号を基準値と照らす"},
    #  "処理":["坪 1 が 3.306 m² になるか確かめる","合 1 が 180.390 mL、升 1 が 1.804 L になるか確かめる","貫 1 が 3.750 kg、匁 4 が 15.000 g になるか確かめる"]}
    def test_to_metric_area_volume_mass(self):
        r = wlt.to_metric("坪", 1)
        self.assertEqual((r["value"], r["unit"]), (Decimal("3.306"), "m²"))
        r = wlt.to_metric("合", 1)
        self.assertEqual((r["value"], r["unit"]), (Decimal("180.390"), "mL"))
        r = wlt.to_metric("升", 1)
        self.assertEqual((r["value"], r["unit"]), (Decimal("1.804"), "L"))
        r = wlt.to_metric("貫", 1)
        self.assertEqual((r["value"], r["unit"]), (Decimal("3.750"), "kg"))
        r = wlt.to_metric("匁", 4)
        self.assertEqual((r["value"], r["unit"]), (Decimal("15.000"), "g"))

    # {"責務":{"test_round_trip":"伝統単位から SI 単位に換算し、from_metric で戻すと元の値になることを確かめる"},
    #  "処理":["尺・坪・合・貫・匁の 7 単位を換算して戻す","貫は to_metric が kg で返すので、from_metric の g に合わせて 1000 を掛ける","戻した値が 7.000 になるか確かめる"]}
    def test_round_trip(self):
        # (伝統単位, from_metric の kind, to_metric の値を kind の単位に直す倍率)
        cases = [("尺", "length_mm", 1), ("坪", "area_m2", 1), ("合", "volume_ml", 1),
                 ("貫", "mass_g", 1000), ("匁", "mass_g", 1)]
        for unit, kind, scale in cases:
            with self.subTest(unit=unit):
                metric = wlt.to_metric(unit, 7)["value"] * scale
                back = wlt.from_metric(kind, metric, unit=unit)
                self.assertEqual(back["value"], Decimal("7.000"))
                self.assertEqual(back["unit"], unit)

    # {"責務":{"test_round_half_up":"小数第4位が 5 の値を ROUND_HALF_UP で丸めるか確かめる"},
    #  "処理":["0.006 匁は 0.0225 g となり 0.023 g に丸まるか確かめる","0.0004 匁は 0.0015 g となり 0.002 g に丸まるか確かめる"]}
    def test_round_half_up(self):
        self.assertEqual(wlt.to_metric("匁", "0.006")["value"], Decimal("0.023"))
        self.assertEqual(wlt.to_metric("匁", "0.0004")["value"], Decimal("0.002"))
        self.assertEqual(Decimal("0.0225").quantize(Decimal("0.001"), ROUND_HALF_UP), Decimal("0.023"))

    # {"責務":{"test_unknown_unit_refused":"未知の単位と kind に合わない単位を ValueError で拒否するか確かめる"},
    #  "処理":["町・None・空文字の単位を to_metric に渡す","kind に合わない単位を from_metric に渡す"]}
    def test_unknown_unit_refused(self):
        for unit in ["町", None, ""]:
            with self.subTest(unit=unit), self.assertRaises(ValueError):
                wlt.to_metric(unit, 1)
        with self.assertRaises(ValueError):
            wlt.from_metric("length_mm", 1, unit="坪")

    # {"責務":{"test_negative_refused":"負の値を ValueError で拒否し、0 は 0 のまま換算するか確かめる"},
    #  "処理":["to_metric に -1 を渡す","from_metric に文字列の -0.5 を渡す","0 の換算結果が 0.000 になるか確かめる"]}
    def test_negative_refused(self):
        with self.assertRaises(ValueError):
            wlt.to_metric("尺", -1)
        with self.assertRaises(ValueError):
            wlt.from_metric("mass_g", "-0.5")
        self.assertEqual(wlt.to_metric("尺", 0)["value"], Decimal("0.000"))

    # {"責務":{"test_unknown_kind_refused":"未知の kind を ValueError で拒否するか確かめる"},
    #  "処理":["length_m・空文字・None を from_metric に渡す"]}
    def test_unknown_kind_refused(self):
        for kind in ["length_m", "", None]:
            with self.subTest(kind=kind), self.assertRaises(ValueError):
                wlt.from_metric(kind, 1)

    # {"責務":{"test_bad_values_refused":"数値でない値・bool・有限でない値を ValueError で拒否するか確かめる"},
    #  "処理":["abc・bool・NaN・無限大を to_metric に渡す"]}
    def test_bad_values_refused(self):
        for value in ["abc", "", True, float("nan"), "inf"]:
            with self.subTest(value=value), self.assertRaises(ValueError):
                wlt.to_metric("尺", value)

    # {"責務":{"test_display_and_types":"戻り値の型・小数の桁・表示の文が仕様どおりか確かめる"},
    #  "処理":["value が Decimal で小数第3位になるか確かめる","display が 1 尺 = 303.030 mm の形になるか確かめる"]}
    def test_display_and_types(self):
        r = wlt.to_metric("尺", 1)
        self.assertIsInstance(r["value"], Decimal)
        self.assertEqual(r["value"].as_tuple().exponent, -3)
        self.assertEqual(r["display"], "1 尺 = 303.030 mm")

    # {"責務":{"test_from_metric_defaults":"from_metric の既定の単位と匁への指定が正しいか確かめる"},
    #  "処理":["303.03 mm が 1.000 尺になるか確かめる","3750 g が既定で 1.000 貫、匁指定で 1000.000 匁になるか確かめる"]}
    def test_from_metric_defaults(self):
        r = wlt.from_metric("length_mm", "303.03")
        self.assertEqual((r["value"], r["unit"]), (Decimal("1.000"), "尺"))
        r = wlt.from_metric("mass_g", 3750)
        self.assertEqual((r["value"], r["unit"]), (Decimal("1.000"), "貫"))
        r = wlt.from_metric("mass_g", 3750, unit="匁")
        self.assertEqual((r["value"], r["unit"]), (Decimal("1000.000"), "匁"))

    # {"責務":{"test_reference_constant":"参考値の 1 間四方の面積が坪の値を小数第4位に丸めた値と一致するか確かめる"},
    #  "処理":["坪の基準値を小数第4位に丸め、参考値 3.3058 と比べる"]}
    def test_reference_constant(self):
        self.assertEqual(wlt.TSUBO_M2.quantize(Decimal("0.0001"), ROUND_HALF_UP), wlt.KEN_SQUARE_M2)

    # {"責務":{"test_zero_boundary":"0 の値が全単位で 0 の結果になり、from_metric でも 0 から戻ることを確かめる"},
    #  "処理":["全単位の to_metric に 0 を渡し、結果が 0.000 になるか確かめる","from_metric に 0 を渡し、各単位で 0.000 になるか確かめる"]}
    def test_zero_boundary(self):
        for unit in ["尺", "寸", "間", "坪", "合", "升", "貫", "匁"]:
            with self.subTest(unit=unit):
                r = wlt.to_metric(unit, 0)
                self.assertEqual(r["value"], Decimal("0.000"))
                self.assertEqual(r["display"].split(" = ")[1].split(" ")[0], "0.000")
        self.assertEqual(wlt.from_metric("length_mm", 0)["value"], Decimal("0.000"))
        self.assertEqual(wlt.from_metric("mass_g", "0", unit="匁")["value"], Decimal("0.000"))

    # {"責務":{"test_large_value_round_trip":"大きな値でも伝統単位と SI 単位の往復が一致し、指数表記にならないことを確かめる"},
    #  "処理":["尺・坪・貫・匁の 10 万から 100 万の値を換算して戻す","大きな値の表示文字列に指数表記が出ないか確かめる"]}
    def test_large_value_round_trip(self):
        cases = [("尺", "length_mm", 1), ("坪", "area_m2", 1), ("貫", "mass_g", 1000), ("匁", "mass_g", 1)]
        for unit, kind, scale in cases:
            with self.subTest(unit=unit):
                metric = wlt.to_metric(unit, 1000000)["value"] * scale
                back = wlt.from_metric(kind, metric, unit=unit)
                self.assertEqual(back["value"], Decimal("1000000.000"))
        r = wlt.from_metric("area_m2", "1000000000000")
        self.assertNotIn("E", r["display"])
        self.assertNotIn("e", r["display"])

    # {"責務":{"test_fraction_round_trip":"小数の値（0.5 匁・0.3 匁など）が往復で一致することを確かめる"},
    #  "処理":["0.5 匁と 0.3 匁を g に換算し、匁に戻して元の値に一致するか確かめる","0.0025 g を匁に換算すると 0.001 匁になるか確かめる"]}
    def test_fraction_round_trip(self):
        for value in ["0.5", "0.3", "2.5"]:
            with self.subTest(value=value):
                grams = wlt.to_metric("匁", value)["value"]
                back = wlt.from_metric("mass_g", grams, unit="匁")
                self.assertEqual(back["value"], Decimal(value).quantize(Decimal("0.001")))
        self.assertEqual(wlt.from_metric("mass_g", "0.0025", unit="匁")["value"], Decimal("0.001"))

    # {"責務":{"test_rounding_boundary":"0.001 の桁の境界で、四捨五入の結果が仕様どおりになることを確かめる"},
    #  "処理":["0.002 匁は 0.0075 g となり 0.008 g に丸まるか確かめる","0.009375 匁を匁に換算すると 0.0025 から 0.003 に丸まるか確かめる"]}
    def test_rounding_boundary(self):
        self.assertEqual(wlt.to_metric("匁", "0.002")["value"], Decimal("0.008"))
        self.assertEqual(wlt.from_metric("mass_g", "0.009375", unit="匁")["value"], Decimal("0.003"))
        self.assertEqual(wlt.to_metric("寸", "0.0001")["value"], Decimal("0.003"))

    # {"責務":{"test_negative_and_bad_extra":"負の値・非有限の値・負の単位指定が ValueError で拒否されることを確かめる"},
    #  "処理":["to_metric に -0.001 と -inf を渡す","from_metric に -1 と inf を渡す","from_metric の単位に空文字や None を渡す"]}
    def test_negative_and_bad_extra(self):
        bad_calls = [
            lambda: wlt.to_metric("尺", "-0.001"),
            lambda: wlt.to_metric("尺", float("-inf")),
            lambda: wlt.from_metric("mass_g", -1),
            lambda: wlt.from_metric("area_m2", float("inf")),
            lambda: wlt.from_metric("length_mm", 1, unit=""),
            lambda: wlt.from_metric("length_mm", 1, unit="匁"),
        ]
        for call in bad_calls:
            with self.assertRaises(ValueError):
                call()


if __name__ == "__main__":
    unittest.main()
