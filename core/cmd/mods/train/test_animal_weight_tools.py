# 動物の体重の換算（U2312）の試験。標準ライブラリの unittest だけを使う。
# {"責務":{"module":"換算の往復・丸め・未知の単位・負の値・帯の境界と空の帯を確かめる"},
#  "処理":["往復（kg・lb・斤）を確かめる","ROUND_HALF_UP の丸めを確かめる","未知の単位・負の値・数でない値が ValueError になることを確かめる","帯の境界・範囲外・空の帯・昇順違い・label 空を確かめる"],
#  "引数":{},"戻り値":{},"副作用":{"ファイル":"なし","ネットワーク":"なし"}}
import unittest
from decimal import Decimal

import animal_weight_tools as aw

# 試験で使う帯の表（max_kg の昇順）
BANDS = [
    {"max_kg": 1, "label": "小型"},
    {"max_kg": 10, "label": "中型"},
    {"max_kg": 50, "label": "大型"},
]


# {"責務":{"AnimalWeightToolsTest":"animal_weight_tools の換算・丸め・検査・帯の判定を検査する unittest の試験群"}}
class AnimalWeightToolsTest(unittest.TestCase):

    # {"責務":{"test_kin_round_trip_exact":"斤の往復が完全に一致することを確かめる"}}
    def test_kin_round_trip_exact(self):
        kg = aw.to_kilograms(5, "kin")
        self.assertEqual(kg, Decimal("3.000"))
        self.assertEqual(aw.from_kilograms(kg, "kin"), Decimal("5.000"))

    # {"責務":{"test_lb_round_trip_within_rounding":"ポンドの往復が丸めの誤差（0.001 単位）以内に収まることを確かめる"}}
    def test_lb_round_trip_within_rounding(self):
        for lb in (1, 10, 22.5, "150"):
            kg = aw.to_kilograms(lb, "lb")
            back = aw.from_kilograms(kg, "lb")
            self.assertLessEqual(abs(back - Decimal(str(lb))), Decimal("0.001"))

    # {"責務":{"test_known_conversions":"lb・斤・kg の換算の具体値を確かめる"}}
    def test_known_conversions(self):
        self.assertEqual(aw.to_kilograms(1, "lb"), Decimal("0.454"))
        self.assertEqual(aw.to_kilograms(1, "kin"), Decimal("0.600"))
        self.assertEqual(aw.to_kilograms(2.5, "kg"), Decimal("2.500"))
        self.assertEqual(aw.from_kilograms(1, "lb"), Decimal("2.205"))

    # {"責務":{"test_round_half_up":"小数第4位が5の時に切り上がること（HALF_EVEN と区別する）を確かめる"}}
    def test_round_half_up(self):
        # 0.0025 kg は小数第3位で 0.003（偶数丸めなら 0.002 になる）
        self.assertEqual(aw.to_kilograms("0.0025", "kg"), Decimal("0.003"))
        self.assertEqual(aw.from_kilograms("0.0025", "kg"), Decimal("0.003"))

    # {"責務":{"test_unknown_unit_rejected":"未知の単位（大文字・空・None を含む）が ValueError になることを確かめる"}}
    def test_unknown_unit_rejected(self):
        for unit in ("oz", "KG", "", None, 1):
            with self.assertRaises(ValueError):
                aw.to_kilograms(1, unit)
            with self.assertRaises(ValueError):
                aw.from_kilograms(1, unit)

    # {"責務":{"test_negative_value_rejected":"負の値が ValueError になることを確かめる"}}
    def test_negative_value_rejected(self):
        with self.assertRaises(ValueError):
            aw.to_kilograms(-1, "lb")
        with self.assertRaises(ValueError):
            aw.from_kilograms("-0.001", "kin")
        with self.assertRaises(ValueError):
            aw.weight_band(-2, BANDS)

    # {"責務":{"test_invalid_number_rejected":"bool・nan・inf・数でない文字列が ValueError になることを確かめる"}}
    def test_invalid_number_rejected(self):
        for bad in (True, "abc", float("nan"), float("inf"), None):
            with self.assertRaises(ValueError):
                aw.to_kilograms(bad, "kg")

    # {"責務":{"test_band_boundary_inclusive":"max_kg ちょうどがその帯に含まれることを確かめる"}}
    def test_band_boundary_inclusive(self):
        self.assertEqual(aw.weight_band(1, BANDS), "小型")
        self.assertEqual(aw.weight_band(10, BANDS), "中型")
        self.assertEqual(aw.weight_band(Decimal("50"), BANDS), "大型")

    # {"責務":{"test_band_just_above_boundary":"境界をわずかに超えた値が次の帯に入ることを確かめる"}}
    def test_band_just_above_boundary(self):
        self.assertEqual(aw.weight_band("1.001", BANDS), "中型")
        self.assertEqual(aw.weight_band(10.01, BANDS), "大型")

    # {"責務":{"test_band_beyond_last_uses_last":"最後の帯を超える値が最後の帯になることを確かめる"}}
    def test_band_beyond_last_uses_last(self):
        self.assertEqual(aw.weight_band(500, BANDS), "大型")

    # {"責務":{"test_empty_bands_rejected":"空の帯・list でない帯が ValueError になることを確かめる"}}
    def test_empty_bands_rejected(self):
        with self.assertRaises(ValueError):
            aw.weight_band(1, [])
        with self.assertRaises(ValueError):
            aw.weight_band(1, "not-a-list")

    # {"責務":{"test_unsorted_or_empty_label_rejected":"昇順でない帯・label が空の帯が ValueError になることを確かめる"}}
    def test_unsorted_or_empty_label_rejected(self):
        with self.assertRaises(ValueError):
            aw.weight_band(1, [{"max_kg": 10, "label": "中型"}, {"max_kg": 5, "label": "小型"}])
        with self.assertRaises(ValueError):
            aw.weight_band(1, [{"max_kg": 10, "label": "  "}])


if __name__ == "__main__":
    unittest.main()
