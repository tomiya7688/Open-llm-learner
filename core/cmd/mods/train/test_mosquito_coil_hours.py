# mosquito_coil_hours（U5224）の試験。標準ライブラリの unittest だけを使う。
# {"責務":{"module":"風の強さごとの使用時間の計算、拒否する入力、表示の形を試験する"}}
import unittest

from mosquito_coil_hours import mosquito_coil_hours


class MosquitoCoilHoursTest(unittest.TestCase):
    # {"責務":{"MosquitoCoilHoursTest":"mosquito_coil_hours の計算結果と拒否する入力を試験する"}}

    # 試験名: 一巻の時間に風の係数を掛け、分単位に切り捨てる
    def test_applies_wind_factor_and_floors_minutes(self):
        # 8 時間（480 分）の中は係数 1.0 でそのまま 8 時間 0 分
        result = mosquito_coil_hours(8, "中")
        self.assertEqual((result["時間"], result["分"]), (8, 0))
        # 弱は 1.1 倍で 528 分、8 時間 48 分
        result = mosquito_coil_hours(8, "弱")
        self.assertEqual((result["時間"], result["分"]), (8, 48))
        # 強は 0.8 倍で 384 分、6 時間 24 分
        result = mosquito_coil_hours(8, "強")
        self.assertEqual((result["時間"], result["分"]), (6, 24))

    # 試験名: 分単位に切り捨てる（小数の分は残さない）
    def test_truncates_fractional_minutes(self):
        # 1 時間 1 分（61 分）に 0.8 を掛けると 48.8 分で、切り捨てて 48 分
        result = mosquito_coil_hours(61 / 60, "強")
        self.assertEqual(result["分"], 48)
        self.assertEqual(result["時間"], 0)

    # 試験名: 負の値や範囲外の入力は ValueError
    def test_rejects_out_of_range_hours(self):
        with self.assertRaises(ValueError):
            mosquito_coil_hours(0, "中")
        with self.assertRaises(ValueError):
            mosquito_coil_hours(-1, "中")
        with self.assertRaises(ValueError):
            mosquito_coil_hours(25, "中")

    # 試験名: 未知の風の強さ、真偽値や文字列の時間は ValueError
    def test_rejects_unknown_wind_and_non_numeric_hours(self):
        with self.assertRaises(ValueError):
            mosquito_coil_hours(8, "無")
        with self.assertRaises(ValueError):
            mosquito_coil_hours(8, None)
        with self.assertRaises(ValueError):
            mosquito_coil_hours(True, "中")
        with self.assertRaises(ValueError):
            mosquito_coil_hours("8", "中")

    # 試験名: 結果の単位（時間と分）と表示の形を確かめる
    def test_result_shape_and_display(self):
        result = mosquito_coil_hours(8, "弱")
        self.assertEqual(set(result.keys()), {"時間", "分", "表示"})
        self.assertEqual(result["表示"], "8時間48分")
        self.assertTrue(0 <= result["分"] <= 59)


if __name__ == "__main__":
    unittest.main()
