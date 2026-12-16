# hike_time（U4712）の試験。標準ライブラリの unittest だけを使う。
# {"責務":{"module":"登山の所要時間の計算と拒否する入力を試験する"}}
import unittest

from hike_time import hike_minutes


class HikeMinutesTest(unittest.TestCase):
    # {"責務":{"HikeMinutesTest":"hike_minutes の計算結果と拒否する入力を試験する"}}

    # 距離と標高差から所要時間を分で返す（登りの換算を含む）
    def test_adds_climb_time_to_flat_time(self):
        # 10 km は平地で 120 分、600 m の登りは 60 分を足して 180 分
        self.assertEqual(hike_minutes(10, 600), 180)

    # 標高差が 0 なら平地の時間だけになる
    def test_flat_route_uses_speed_only(self):
        self.assertEqual(hike_minutes(4, 0), 48)

    # 分の小数は四捨五入して整数の分にする
    def test_rounds_to_nearest_minute(self):
        # 1 km は 12 分、300 m の登りは 30 分。合計 42 分（端数なし）
        self.assertEqual(hike_minutes(1, 300), 42)
        # 0.1 km は 1.2 分、登り 0 は 0 分。四捨五入して 1 分
        self.assertEqual(hike_minutes(0.1, 0), 1)

    # 距離が 0 以下、標高差が負、数値でない、真偽値の時は拒否する
    def test_rejects_invalid_values(self):
        with self.assertRaises(ValueError):
            hike_minutes(0, 100)
        with self.assertRaises(ValueError):
            hike_minutes(-1, 100)
        with self.assertRaises(ValueError):
            hike_minutes(5, -1)
        with self.assertRaises(ValueError):
            hike_minutes("5", 100)
        with self.assertRaises(ValueError):
            hike_minutes(True, 100)


if __name__ == "__main__":
    unittest.main()
