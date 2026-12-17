import unittest

from walk_distance_km import walk_distance_km


class WalkDistanceKmTest(unittest.TestCase):
    # 代表的な値で、式 時間 × 速さ ÷ 60 と四捨五入を確かめる
    def test_normal_values(self):
        self.assertEqual(walk_distance_km(60, 5.0)["値"], 5.0)
        self.assertEqual(walk_distance_km(10, 4.5)["値"], 0.75)
        # 1 × 1.0 ÷ 60 = 0.0166… は小数第二位に四捨五入して 0.02
        self.assertEqual(walk_distance_km(1, 1.0)["値"], 0.02)
        self.assertEqual(walk_distance_km(300, 10.0)["値"], 50.0)

    # 負の値や範囲外の入力は ValueError
    def test_out_of_range_raises(self):
        for minutes, speed in [(0, 5.0), (301, 5.0), (-5, 5.0), (30, 0.9), (30, 10.1), (True, 5.0), (30, "5")]:
            with self.assertRaises(ValueError):
                walk_distance_km(minutes, speed)

    # 結果は float で、表示は「キロメートル」を表す km の二桁小数
    def test_result_type_and_display(self):
        result = walk_distance_km(10, 4.5)
        self.assertIsInstance(result["値"], float)
        self.assertEqual(result["表示"], "0.75 km")


if __name__ == "__main__":
    unittest.main()
