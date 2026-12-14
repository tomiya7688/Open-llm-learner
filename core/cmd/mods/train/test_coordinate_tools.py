# 度分秒と十進度の換算（U2321）の試験。標準ライブラリの unittest だけを使う。
# {"責務":{"module":"往復・南西の符号・範囲外・分と秒の範囲・表示文の注記を確かめる"},
#  "処理":["既知の値の換算を確かめる","十進度から度分秒への換算と往復を確かめる","南・西が負になることを確かめる","緯度と経度の範囲外の ValueError を確かめる","分と秒の範囲外の ValueError を確かめる","丸めと繰り上がりを確かめる","型の不正の ValueError を確かめる","表示文に注記が入ることを確かめる"],
#  "引数":{},"戻り値":{},"副作用":{"ファイル":"なし","ネットワーク":"なし"}}
import unittest
from decimal import Decimal

import coordinate_tools as ct


# {"責務":{"CoordinateToolsTest":"coordinate_tools の換算・範囲・丸め・表示文を確かめる unittest の試験群"}}
class CoordinateToolsTest(unittest.TestCase):

    # {"責務":{"test_known_values":"既知の度分秒と十進度の換算を確かめる"}}
    def test_known_values(self):
        # 東京駅付近の緯度・経度に近い値で確かめる（35°40′52″N、139°46′1″E）
        self.assertEqual(ct.dms_to_decimal(35, 40, 52, "N"), Decimal("35.681111"))
        self.assertEqual(ct.dms_to_decimal(139, 46, 1, "E"), Decimal("139.766944"))

    # {"責務":{"test_round_trip":"十進度を度分秒にし、もう一度十進度に戻しても元の値に一致することを確かめる"}}
    def test_round_trip(self):
        for value, kind in [(Decimal("35.681111"), "lat"), (Decimal("-33.85"), "lat"), (Decimal("151.2"), "lon"), (Decimal("-118.25"), "lon")]:
            with self.subTest(value=value):
                dms = ct.decimal_to_dms(value, kind)
                hemi = dms["hemisphere"]
                # 南・西は負にして戻す
                back = ct.dms_to_decimal(dms["degrees"], dms["minutes"], dms["seconds"], hemi)
                self.assertEqual(back, value.quantize(Decimal("0.000001")))

    # {"責務":{"test_south_and_west_are_negative":"南と西の方位が負の十進度になることを確かめる"}}
    def test_south_and_west_are_negative(self):
        self.assertEqual(ct.dms_to_decimal(33, 51, 0, "S"), Decimal("-33.850000"))
        self.assertEqual(ct.dms_to_decimal(118, 0, 0, "W"), Decimal("-118.000000"))
        # 0 は負にしない
        self.assertEqual(ct.dms_to_decimal(0, 0, 0, "S"), Decimal("0.000000"))
        self.assertEqual(ct.dms_to_decimal(0, 0, 0, "W"), Decimal("0.000000"))
        # 南・西の値は decimal_to_dms で方位に戻る
        self.assertEqual(ct.decimal_to_dms(Decimal("-33.85"), "lat")["hemisphere"], "S")
        self.assertEqual(ct.decimal_to_dms(Decimal("-118.25"), "lon")["hemisphere"], "W")

    # {"責務":{"test_range_out_of_bounds":"緯度と経度の度・方位の範囲外が ValueError になることを確かめる"}}
    def test_range_out_of_bounds(self):
        with self.assertRaises(ValueError):
            ct.dms_to_decimal(91, 0, 0, "N")
        with self.assertRaises(ValueError):
            ct.dms_to_decimal(181, 0, 0, "E")
        # 90 度を超える分・秒は緯度の上限を超えるので拒否する
        with self.assertRaises(ValueError):
            ct.dms_to_decimal(90, 1, 0, "N")
        with self.assertRaises(ValueError):
            ct.dms_to_decimal(90, 0, 0.5, "S")
        with self.assertRaises(ValueError):
            ct.dms_to_decimal(-1, 0, 0, "N")
        with self.assertRaises(ValueError):
            ct.dms_to_decimal(35, 0, 0, "X")
        with self.assertRaises(ValueError):
            ct.decimal_to_dms(Decimal("90.0001"), "lat")
        with self.assertRaises(ValueError):
            ct.decimal_to_dms(Decimal("180.5"), "lon")
        with self.assertRaises(ValueError):
            ct.decimal_to_dms(Decimal("1"), "xy")

    # {"責務":{"test_limit_values_are_allowed":"緯度 90・経度 180 の上限の値が通ることを確かめる"}}
    def test_limit_values_are_allowed(self):
        self.assertEqual(ct.dms_to_decimal(90, 0, 0, "N"), Decimal("90.000000"))
        self.assertEqual(ct.dms_to_decimal(180, 0, 0, "W"), Decimal("-180.000000"))
        self.assertEqual(ct.decimal_to_dms(Decimal("-90"), "lat")["hemisphere"], "S")
        self.assertEqual(ct.decimal_to_dms(Decimal("180"), "lon")["degrees"], 180)

    # {"責務":{"test_minutes_range":"分が 0〜59 の範囲で、60 と負の値が ValueError になることを確かめる"}}
    def test_minutes_range(self):
        self.assertEqual(ct.dms_to_decimal(10, 59, 0, "N"), Decimal("10.983333"))
        with self.assertRaises(ValueError):
            ct.dms_to_decimal(10, 60, 0, "N")
        with self.assertRaises(ValueError):
            ct.dms_to_decimal(10, -1, 0, "N")
        # 分は整数で指定する
        with self.assertRaises(ValueError):
            ct.dms_to_decimal(10, 30.5, 0, "N")

    # {"責務":{"test_seconds_range":"秒が 0 以上 60 未満で、60 と負の値が ValueError になることを確かめる"}}
    def test_seconds_range(self):
        self.assertEqual(ct.dms_to_decimal(0, 0, 59.99, "E"), Decimal("0.016664"))
        with self.assertRaises(ValueError):
            ct.dms_to_decimal(10, 0, 60, "N")
        with self.assertRaises(ValueError):
            ct.dms_to_decimal(10, 0, -0.1, "N")

    # {"責務":{"test_decimal_rounding_half_up":"十進度の小数第6位が ROUND_HALF_UP で丸められることを確かめる"}}
    def test_decimal_rounding_half_up(self):
        # 0.0018 秒は 0.0000005 度で、五の切り上げで小数第6位が 1 になる
        self.assertEqual(ct.dms_to_decimal(0, 0, Decimal("0.0018"), "N"), Decimal("0.000001"))

    # {"責務":{"test_decimal_to_dms_known_and_seconds_rounding":"十進度から度分秒（秒は小数第2位）への換算を確かめる"}}
    def test_decimal_to_dms_known_and_seconds_rounding(self):
        r = ct.decimal_to_dms(Decimal("35.6811"), "lat")
        self.assertEqual((r["degrees"], r["minutes"], r["hemisphere"]), (35, 40, "N"))
        self.assertEqual(r["seconds"], Decimal("51.96"))
        # 秒が 60.00 に繰り上がる時は分と度へ送る
        r2 = ct.decimal_to_dms(Decimal("10.9999999"), "lat")
        self.assertEqual((r2["degrees"], r2["minutes"], r2["seconds"]), (11, 0, Decimal("0.00")))

    # {"責務":{"test_type_errors":"bool・文字列・nan・inf などの型の不正が ValueError になることを確かめる"}}
    def test_type_errors(self):
        with self.assertRaises(ValueError):
            ct.dms_to_decimal(True, 0, 0, "N")
        with self.assertRaises(ValueError):
            ct.dms_to_decimal("abc", 0, 0, "N")
        with self.assertRaises(ValueError):
            ct.dms_to_decimal(float("nan"), 0, 0, "N")
        with self.assertRaises(ValueError):
            ct.decimal_to_dms(float("inf"), "lon")
        with self.assertRaises(ValueError):
            ct.decimal_to_dms(None, "lat")

    # {"責務":{"test_display_mentions_scope_note":"表示文に方位名と測地系・平面直角座標の注記が入ることを確かめる"}}
    def test_display_mentions_scope_note(self):
        r = ct.decimal_to_dms(Decimal("139.5"), "lon")
        self.assertIn("東経", r["display"])
        self.assertIn("日本測地系・世界測地系", r["display"])
        self.assertIn("平面直角座標", r["display"])


if __name__ == "__main__":
    unittest.main()
