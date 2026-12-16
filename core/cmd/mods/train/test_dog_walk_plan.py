# 犬の散歩の距離（U5210）の試験。標準ライブラリの unittest だけを使う。
# {"責務":{"module":"dog_walk_plan の計算結果と拒否する入力を試験する"}}
import unittest

from dog_walk_plan import dog_walk_plan


class DogWalkPlanTest(unittest.TestCase):
    # {"責務":{"DogWalkPlanTest":"dog_walk_plan の計算結果と拒否する入力を試験する"}}

    # 試験名: 時間を 60 で割って速さを掛けた距離になる
    def test_distance_is_time_over_sixty_times_speed(self):
        # 30 分（0.5 時間）を時速 4 キロメートルで歩くと 2 キロメートル
        result = dog_walk_plan(30, 4)
        self.assertEqual(result["距離"], 2.0)

    # 試験名: 割り切れない距離は小数第二位に丸める
    def test_rounds_to_two_decimals(self):
        # 1 分は 1/60 時間。時速 1 キロメートルで 0.0166… → 0.02
        self.assertEqual(dog_walk_plan(1, 1)["距離"], 0.02)
        # 7 分（0.1166…時間）を時速 5 キロメートルで歩くと 0.5833… → 0.58
        self.assertEqual(dog_walk_plan(7, 5)["距離"], 0.58)

    # 試験名: ちょうど半分（0.125）は四捨五入で 0.13 になる
    def test_half_is_rounded_up(self):
        # 15 分（0.25 時間）を時速 0.5 キロメートルで歩くと 0.125 → 0.13
        self.assertEqual(dog_walk_plan(15, 0.5)["距離"], 0.13)

    # 試験名: 時間が 0 分の時は距離 0 になる
    def test_zero_minutes_gives_zero(self):
        result = dog_walk_plan(0, 4)
        self.assertEqual(result["距離"], 0.0)
        self.assertEqual(result["表示"], "0.00 キロメートル")

    # 試験名: 負の値や範囲外の入力は拒否する
    def test_rejects_out_of_range_values(self):
        with self.assertRaises(ValueError):
            dog_walk_plan(-1, 4)
        with self.assertRaises(ValueError):
            dog_walk_plan(1441, 4)
        with self.assertRaises(ValueError):
            dog_walk_plan(30, 0)
        with self.assertRaises(ValueError):
            dog_walk_plan(30, 21)

    # 試験名: 数値でない値、真偽値、無限大・NaN は拒否する
    def test_rejects_non_numeric_values(self):
        with self.assertRaises(ValueError):
            dog_walk_plan("30", 4)
        with self.assertRaises(ValueError):
            dog_walk_plan(30, True)
        with self.assertRaises(ValueError):
            dog_walk_plan(float("nan"), 4)
        with self.assertRaises(ValueError):
            dog_walk_plan(30, float("inf"))

    # 試験名: 結果の単位（キロメートル）と表示の形を確かめる
    def test_result_unit_and_display(self):
        result = dog_walk_plan(30, 4)
        self.assertEqual(result["単位"], "キロメートル")
        self.assertEqual(result["表示"], "2.00 キロメートル")


if __name__ == "__main__":
    unittest.main()
