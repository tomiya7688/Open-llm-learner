# hike_rest_stops（U5425）の試験。標準ライブラリの unittest だけを使う。
# {"責務":{"module":"登山の休憩の回数の計算と、拒否する入力を試験する"}}
import unittest

from hike_rest_stops import hike_rest_stops


class HikeRestStopsTest(unittest.TestCase):
    # {"責務":{"HikeRestStopsTest":"hike_rest_stops の回数、切り捨ての境目、範囲外の拒否、結果の単位と表示を試験する"}}

    # 試験名: 代表的な値（登り 1000 m → 3 回、距離 12.3 km → 2 回、合計 5 回）
    def test_typical_values(self):
        self.assertEqual(hike_rest_stops(12.3, 1000)["count"], 5)
        # 距離 5 km、登り 300 m → 1 + 1 = 2 回
        self.assertEqual(hike_rest_stops(5, 300)["count"], 2)

    # 試験名: 切り捨ての境目（距離 4.9 と 5、登り 299 と 300）
    def test_floor_boundaries(self):
        self.assertEqual(hike_rest_stops(4.9, 0)["count"], 0)
        self.assertEqual(hike_rest_stops(5, 0)["count"], 1)
        self.assertEqual(hike_rest_stops(9.9, 0)["count"], 1)
        self.assertEqual(hike_rest_stops(10, 0)["count"], 2)
        self.assertEqual(hike_rest_stops(0.1, 299)["count"], 0)
        self.assertEqual(hike_rest_stops(0.1, 300)["count"], 1)

    # 試験名: 範囲の下限と上限（最小 0.1 km・0 m、最大 100 km・5000 m）
    def test_range_ends(self):
        self.assertEqual(hike_rest_stops(0.1, 0)["count"], 0)
        self.assertEqual(hike_rest_stops(100, 5000)["count"], 36)

    # 試験名: 負の値や範囲外の入力は ValueError
    def test_rejects_out_of_range(self):
        with self.assertRaises(ValueError):
            hike_rest_stops(0.05, 0)
        with self.assertRaises(ValueError):
            hike_rest_stops(100.1, 0)
        with self.assertRaises(ValueError):
            hike_rest_stops(5, -1)
        with self.assertRaises(ValueError):
            hike_rest_stops(5, 5000.1)

    # 試験名: 数値でない入力（bool、文字列、NaN）は ValueError
    def test_rejects_non_numeric(self):
        with self.assertRaises(ValueError):
            hike_rest_stops(True, 0)
        with self.assertRaises(ValueError):
            hike_rest_stops(5, "300")
        with self.assertRaises(ValueError):
            hike_rest_stops(float("nan"), 0)

    # 試験名: 結果の単位（回）と表示の形
    def test_unit_and_text(self):
        result = hike_rest_stops(12.3, 1000)
        self.assertEqual(result["unit"], "回")
        self.assertIsInstance(result["count"], int)
        self.assertEqual(result["text"], "休憩は 5 回です")


if __name__ == "__main__":
    unittest.main()
