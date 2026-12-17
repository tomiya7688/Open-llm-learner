# steps_to_km（U5318）の試験。標準ライブラリの unittest だけを使う。
# {"責務":{"module":"歩数から距離の計算、範囲外の拒否、結果の表示を試験する"}}
import unittest

from steps_to_km import steps_to_km


class StepsToKmTest(unittest.TestCase):
    # {"責務":{"StepsToKmTest":"steps_to_km の計算結果と拒否する入力を試験する"}}

    # 試験名: 代表的な値で距離を小数第二位に丸める
    def test_typical_distance(self):
        # 身長 170cm の歩幅は 0.7055m、10000 歩は 7.055km → 7.06（四捨五入）
        self.assertEqual(steps_to_km(10000, 170)["距離"], 7.06)
        # 0 歩は 0.00 キロメートル
        self.assertEqual(steps_to_km(0, 170)["距離"], 0.0)
        # 身長 100cm の歩幅は 0.415m、1000 歩は 0.415km → 0.42
        self.assertEqual(steps_to_km(1000, 100)["距離"], 0.42)

    # 試験名: 負の値や範囲外の入力は ValueError
    def test_rejects_negative_and_out_of_range(self):
        with self.assertRaises(ValueError):
            steps_to_km(-1, 170)          # 負の歩数
        with self.assertRaises(ValueError):
            steps_to_km(200001, 170)      # 歩数の上限超え
        with self.assertRaises(ValueError):
            steps_to_km(1000, 99.9)       # 身長の下限未満
        with self.assertRaises(ValueError):
            steps_to_km(1000, 220.1)      # 身長の上限超え
        with self.assertRaises(ValueError):
            steps_to_km("1000", 170)      # 数値でない
        with self.assertRaises(ValueError):
            steps_to_km(1000, False)      # 真偽値は拒否

    # 試験名: 結果は距離（数値）、表示は「キロメートル」を含む
    def test_result_type_and_display(self):
        result = steps_to_km(10000, 170)
        self.assertIsInstance(result["距離"], float)
        self.assertEqual(result["表示"], "7.06 キロメートル")


if __name__ == "__main__":
    unittest.main()
