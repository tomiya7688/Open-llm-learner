# water_station_count（U5515）の試験。標準ライブラリの unittest だけを使う。
# {"責務":{"module":"給水所の数の計算と、拒否する入力を試験する"}}
import unittest

from water_station_count import water_station_count


class WaterStationCountTest(unittest.TestCase):
    # {"責務":{"WaterStationCountTest":"water_station_count の数と拒否する入力を試験する"}}

    # 試験名: 距離 ÷ 間隔を切り捨てて給水所の数を返す
    def test_floor_of_distance_over_interval(self):
        # 10 ÷ 3 = 3.33… は 3
        self.assertEqual(water_station_count(10, 3), 3)
        # 10 ÷ 2.5 = 4 はちょうど 4
        self.assertEqual(water_station_count(10, 2.5), 4)
        # 距離が間隔より短い時は 0
        self.assertEqual(water_station_count(1, 5), 0)

    # 試験名: 範囲外・負の値・無限大・bool は ValueError
    def test_out_of_range_or_invalid_raises(self):
        # 距離が 0 と上限超え
        with self.assertRaises(ValueError):
            water_station_count(0, 2)
        with self.assertRaises(ValueError):
            water_station_count(101, 2)
        # 間隔が下限未満と上限超え
        with self.assertRaises(ValueError):
            water_station_count(10, 0.4)
        with self.assertRaises(ValueError):
            water_station_count(10, 21)
        # 無限大と bool
        with self.assertRaises(ValueError):
            water_station_count(float("inf"), 2)
        with self.assertRaises(ValueError):
            water_station_count(10, True)

    # 試験名: 結果は整数の数で返る
    def test_result_is_int_count(self):
        # 戻り値の型は int で、表示は給水所の数（箇所）として読める
        count = water_station_count(42.195, 5)
        self.assertIsInstance(count, int)
        self.assertEqual(count, 8)


if __name__ == "__main__":
    unittest.main()
