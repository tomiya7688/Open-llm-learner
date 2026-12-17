# planting_plant_count（U5412）の試験。標準ライブラリの unittest だけを使う。
# {"責務":{"module":"株数の切り捨て、範囲外の拒否、表示文を試験する"}}
import unittest

from planting_plant_count import planting_plant_count, planting_plant_count_display


class PlantingPlantCountTest(unittest.TestCase):
    # {"責務":{"PlantingPlantCountTest":"株数の計算と拒否する入力、表示文を試験する"}}

    # 試験名: 代表的な値を切り捨てで求める
    def test_representative_values_floor(self):
        # 1 平方メートル、間隔 30 cm → 10000 ÷ 900 = 11.1… → 11 株
        self.assertEqual(planting_plant_count(1.0, 30), 11)
        # 10 平方メートル、間隔 50 cm → 100000 ÷ 2500 = 40 株ちょうど
        self.assertEqual(planting_plant_count(10.0, 50), 40)

    # 試験名: 負の値や範囲外の入力は ValueError
    def test_rejects_out_of_range_and_negative(self):
        with self.assertRaises(ValueError):
            planting_plant_count(-1.0, 30)
        with self.assertRaises(ValueError):
            planting_plant_count(0.05, 30)
        with self.assertRaises(ValueError):
            planting_plant_count(1001.0, 30)
        with self.assertRaises(ValueError):
            planting_plant_count(1.0, 4)
        with self.assertRaises(ValueError):
            planting_plant_count(1.0, 201)
        with self.assertRaises(ValueError):
            planting_plant_count(1.0, False)

    # 試験名: 結果は整数の株数で、表示文は単位「株」を付ける
    def test_result_is_int_plants_and_display(self):
        count = planting_plant_count(1.0, 30)
        self.assertIsInstance(count, int)
        self.assertEqual(planting_plant_count_display(count), "11 株")
        self.assertEqual(planting_plant_count_display(0), "0 株")

    # 試験名: 表示文は負の値や整数でない値を拒否する
    def test_display_rejects_bad_count(self):
        with self.assertRaises(ValueError):
            planting_plant_count_display(-1)
        with self.assertRaises(ValueError):
            planting_plant_count_display(2.5)


if __name__ == "__main__":
    unittest.main()
