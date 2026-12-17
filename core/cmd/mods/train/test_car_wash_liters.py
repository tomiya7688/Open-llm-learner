# car_wash_liters（U5406）の試験。標準ライブラリの unittest だけを使う。
# {"責務":{"module":"洗車の水の量の計算、範囲外の拒否、結果の型と表示を試験する"}}
import unittest

from car_wash_liters import car_wash_liters


class CarWashLitersTest(unittest.TestCase):
    # {"責務":{"CarWashLitersTest":"car_wash_liters の計算結果と拒否する入力を試験する"}}

    # 試験名: 代表的な値で時間 × 流量が小数第一位に四捨五入される
    def test_representative_values(self):
        self.assertEqual(car_wash_liters(10, 12.5)["値"], 125.0)
        self.assertEqual(car_wash_liters(3, 1.05)["値"], 3.2)  # 3.15 を四捨五入
        self.assertEqual(car_wash_liters(120, 20.0)["値"], 2400.0)

    # 試験名: 負の値や範囲外の入力は ValueError
    def test_rejects_negative_and_out_of_range(self):
        with self.assertRaises(ValueError):
            car_wash_liters(-1, 10.0)
        with self.assertRaises(ValueError):
            car_wash_liters(0, 10.0)
        with self.assertRaises(ValueError):
            car_wash_liters(121, 10.0)
        with self.assertRaises(ValueError):
            car_wash_liters(10, 0.9)
        with self.assertRaises(ValueError):
            car_wash_liters(10, 20.1)
        with self.assertRaises(ValueError):
            car_wash_liters(True, 10.0)

    # 試験名: 結果の型と表示の形（リットル）を確かめる
    def test_result_type_and_display(self):
        result = car_wash_liters(10, 12.5)
        self.assertIsInstance(result["値"], float)
        self.assertEqual(result["表示"], "125.0 リットル")
        self.assertEqual(car_wash_liters(3, 1.05)["表示"], "3.2 リットル")


if __name__ == "__main__":
    unittest.main()
