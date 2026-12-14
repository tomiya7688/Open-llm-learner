# 酒の度数の換算と割り水（U2403）の試験。標準ライブラリの unittest だけを使う。
# {"責務":{"module":"混合・割り水・温度補正の正常系、境界、不正入力の ValueError を確かめる"},
#  "処理":["混合の計算と境界（体積 0・度数 0 と 100）を確かめる","割り水の量・目標と現在が同じ場合・境界を確かめる","温度補正の表にある温度・直線補間・範囲外を確かめる","不正入力が ValueError になることを確かめる"],
#  "引数":{},"戻り値":{},"副作用":{"ファイル":"なし","ネットワーク":"なし"}}
import unittest

import alcohol_tools as at

# 試験で使う補正表（試験専用の値であり、本体には持たせない）
TABLE = {10.0: -0.5, 20.0: 0.0, 30.0: 0.5}


# {"責務":{"AlcoholToolsTest":"alcohol_tools の混合・割り水・温度補正と不正入力を検査する unittest の試験群"}}
class AlcoholToolsTest(unittest.TestCase):

    # {"責務":{"test_mix_equal_volumes":"同量の同じ度数を混ぜても度数が変わらないことを確かめる"}}
    def test_mix_equal_volumes(self):
        self.assertAlmostEqual(at.mix_abv(2, 40, 2, 40)["abv"], 40.0)

    # {"責務":{"test_mix_weighted":"体積で重み付けした度数になることを確かめる"}}
    def test_mix_weighted(self):
        # 10L の 40% と 10L の 0% を混ぜると 20%
        self.assertAlmostEqual(at.mix_abv(10, 40, 10, 0)["abv"], 20.0)
        # 1L の 50% と 3L の 10% は (0.5 + 0.3) / 4 = 20%
        self.assertAlmostEqual(at.mix_abv(1, 50, 3, 10)["abv"], 20.0)

    # {"責務":{"test_mix_one_side_zero_volume":"片方の体積が 0 なら、もう一方の度数になることを確かめる"}}
    def test_mix_one_side_zero_volume(self):
        self.assertAlmostEqual(at.mix_abv(0, 40, 5, 12)["abv"], 12.0)
        self.assertAlmostEqual(at.mix_abv(5, 12, 0, 40)["abv"], 12.0)

    # {"責務":{"test_mix_abv_boundaries":"度数 0 と 100 の境界を受け付けることを確かめる"}}
    def test_mix_abv_boundaries(self):
        self.assertAlmostEqual(at.mix_abv(1, 0, 1, 100)["abv"], 50.0)
        self.assertAlmostEqual(at.mix_abv(1, 100, 1, 100)["abv"], 100.0)

    # {"責務":{"test_mix_invalid_inputs":"混合の不正入力が ValueError になることを確かめる"}}
    def test_mix_invalid_inputs(self):
        # 度数が範囲の外
        with self.assertRaises(ValueError):
            at.mix_abv(1, -0.1, 1, 10)
        with self.assertRaises(ValueError):
            at.mix_abv(1, 10, 1, 100.1)
        # 体積が負
        with self.assertRaises(ValueError):
            at.mix_abv(-1, 10, 1, 10)
        # 体積の合計が 0
        with self.assertRaises(ValueError):
            at.mix_abv(0, 10, 0, 20)
        # 数でない・bool・有限でない値
        with self.assertRaises(ValueError):
            at.mix_abv(1, "40", 1, 10)
        with self.assertRaises(ValueError):
            at.mix_abv(True, 40, 1, 10)
        with self.assertRaises(ValueError):
            at.mix_abv(1, float("nan"), 1, 10)

    # {"責務":{"test_water_to_dilute_basic":"目標の度数にする加水量を確かめる"}}
    def test_water_to_dilute_basic(self):
        # 10L の 40% を 20% にするには 10L の水を加えて 20L にする
        self.assertAlmostEqual(at.water_to_dilute(10, 40, 20)["water_l"], 10.0)
        # 純アルコール 4L を 10% にするには体積 40L、加水は 30L
        self.assertAlmostEqual(at.water_to_dilute(10, 40, 10)["water_l"], 30.0)

    # {"責務":{"test_water_to_dilute_same_abv":"目標と現在が同じなら加水量が 0 になることを確かめる"}}
    def test_water_to_dilute_same_abv(self):
        self.assertAlmostEqual(at.water_to_dilute(7, 25, 25)["water_l"], 0.0)

    # {"責務":{"test_water_to_dilute_boundaries":"体積 0 と目標の下限に近い値を確かめる"}}
    def test_water_to_dilute_boundaries(self):
        # 体積 0 なら水も 0
        self.assertAlmostEqual(at.water_to_dilute(0, 40, 10)["water_l"], 0.0)
        # 度数 100 の酒を同じ 100 にする（目標の上限の境界）なら水は 0
        self.assertAlmostEqual(at.water_to_dilute(3, 100, 100)["water_l"], 0.0)

    # {"責務":{"test_water_to_dilute_invalid_inputs":"割り水の不正入力が ValueError になることを確かめる"}}
    def test_water_to_dilute_invalid_inputs(self):
        # 目標が現在より高い（割り水ではない）
        with self.assertRaises(ValueError):
            at.water_to_dilute(10, 20, 30)
        # 目標が 0 以下（水が無限に必要）
        with self.assertRaises(ValueError):
            at.water_to_dilute(10, 40, 0)
        # 度数が範囲の外
        with self.assertRaises(ValueError):
            at.water_to_dilute(10, 101, 20)
        with self.assertRaises(ValueError):
            at.water_to_dilute(10, 40, -1)
        # 体積が負
        with self.assertRaises(ValueError):
            at.water_to_dilute(-10, 40, 20)
        # inf・bool は拒否
        with self.assertRaises(ValueError):
            at.water_to_dilute(float("inf"), 40, 20)
        with self.assertRaises(ValueError):
            at.water_to_dilute(10, False, 0)

    # {"責務":{"test_correct_reading_table_hit":"表にある温度で補正量が正しく使われることを確かめる"}}
    def test_correct_reading_table_hit(self):
        # 測定 30℃、基準 20℃: 補正量は 0.5 − 0.0 = 0.5 を加える
        self.assertAlmostEqual(at.correct_reading(15.0, 30, 20, TABLE)["corrected"], 15.5)
        # 測定 10℃、基準 20℃: 補正量は −0.5 − 0.0 = −0.5 を加える
        self.assertAlmostEqual(at.correct_reading(15.0, 10, 20, TABLE)["corrected"], 14.5)

    # {"責務":{"test_correct_reading_same_temperature":"測定温度と基準温度が同じなら読みが変わらないことを確かめる"}}
    def test_correct_reading_same_temperature(self):
        self.assertAlmostEqual(at.correct_reading(12.3, 25, 25, TABLE)["corrected"], 12.3)

    # {"責務":{"test_correct_reading_linear_interpolation":"表にない温度が直線補間されることを確かめる"}}
    def test_correct_reading_linear_interpolation(self):
        # 15℃ は 10℃(−0.5) と 20℃(0.0) の中点なので −0.25
        self.assertAlmostEqual(at.correct_reading(10.0, 15, 20, TABLE)["corrected"], 9.75)
        # 25℃ は 20℃(0.0) と 30℃(0.5) の中点なので 0.25
        self.assertAlmostEqual(at.correct_reading(10.0, 25, 20, TABLE)["corrected"], 10.25)

    # {"責務":{"test_correct_reading_table_bounds":"表の端の温度（下限・上限）を受け付けることを確かめる"}}
    def test_correct_reading_table_bounds(self):
        self.assertAlmostEqual(at.correct_reading(10.0, 10, 20, TABLE)["corrected"], 9.5)
        self.assertAlmostEqual(at.correct_reading(10.0, 30, 20, TABLE)["corrected"], 10.5)

    # {"責務":{"test_correct_reading_single_entry_table":"1 件だけの表でその温度に一致する場合を確かめる"}}
    def test_correct_reading_single_entry_table(self):
        self.assertAlmostEqual(at.correct_reading(10.0, 20, 20, {20.0: 0.0})["corrected"], 10.0)

    # {"責務":{"test_correct_reading_invalid_inputs":"温度補正の不正入力が ValueError になることを確かめる"}}
    def test_correct_reading_invalid_inputs(self):
        # 表の範囲の外（外挿しない）
        with self.assertRaises(ValueError):
            at.correct_reading(10.0, 9.9, 20, TABLE)
        with self.assertRaises(ValueError):
            at.correct_reading(10.0, 30.1, 20, TABLE)
        # 基準温度が表の範囲の外
        with self.assertRaises(ValueError):
            at.correct_reading(10.0, 20, 40, TABLE)
        # 表が空・辞書でない
        with self.assertRaises(ValueError):
            at.correct_reading(10.0, 20, 20, {})
        with self.assertRaises(ValueError):
            at.correct_reading(10.0, 20, 20, [(20, 0.0)])
        # 表の値が数でない
        with self.assertRaises(ValueError):
            at.correct_reading(10.0, 20, 20, {20.0: "0"})
        # 読みが数でない・有限でない
        with self.assertRaises(ValueError):
            at.correct_reading(None, 20, 20, TABLE)
        with self.assertRaises(ValueError):
            at.correct_reading(float("nan"), 20, 20, TABLE)


if __name__ == "__main__":
    unittest.main()
