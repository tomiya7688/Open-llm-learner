# water_intake_liters（U5319）の試験。標準ライブラリの unittest だけを使う。
# {"責務":{"module":"水分補給の目安の計算、範囲の下限・上限、範囲外の拒否、結果の表示を試験する"}}
import unittest

from water_intake_liters import water_intake_liters


class WaterIntakeLitersTest(unittest.TestCase):
    # {"責務":{"WaterIntakeLitersTest":"water_intake_liters の計算結果と拒否する入力を試験する"}}

    # 試験名: 代表的な値で目安を小数第一位に丸める
    def test_typical_values(self):
        # 60kg×0.03 = 1.8、運動 0 分 → 1.8
        self.assertEqual(water_intake_liters(60, 0)["リットル"], 1.8)
        # 60kg + 30分: 1.8 + 1×0.35 = 2.15 → 2.2（四捨五入）
        self.assertEqual(water_intake_liters(60, 30)["リットル"], 2.2)
        # 体重 50kg・運動 0 分は 1.5 リットル
        self.assertEqual(water_intake_liters(50, 0)["リットル"], 1.5)

    # 試験名: 結果は 0.5〜6.0 の範囲に収まる（下限・上限の確認）
    def test_result_clamped_to_range(self):
        # 体重 5kg・運動 0 分は 0.15 → 下限 0.5
        self.assertEqual(water_intake_liters(5, 0)["リットル"], 0.5)
        # 体重 200kg・運動 600 分は 6.0 + 7.0 = 13.0 → 上限 6.0
        self.assertEqual(water_intake_liters(200, 600)["リットル"], 6.0)

    # 試験名: 負の値や範囲外の入力は ValueError
    def test_rejects_negative_and_out_of_range(self):
        with self.assertRaises(ValueError):
            water_intake_liters(4.9, 0)   # 体重の下限未満
        with self.assertRaises(ValueError):
            water_intake_liters(200.1, 0) # 体重の上限超え
        with self.assertRaises(ValueError):
            water_intake_liters(60, -1)   # 運動は負にできない
        with self.assertRaises(ValueError):
            water_intake_liters(60, 601)  # 運動の上限超え
        with self.assertRaises(ValueError):
            water_intake_liters("60", 0)  # 数値でない
        with self.assertRaises(ValueError):
            water_intake_liters(60, True) # 真偽値は拒否

    # 試験名: 結果は数値（リットル）、表示は「リットル」を含む
    def test_result_type_and_display(self):
        result = water_intake_liters(60, 30)
        self.assertIsInstance(result["リットル"], float)
        self.assertEqual(result["表示"], "2.2 リットル")


if __name__ == "__main__":
    unittest.main()
