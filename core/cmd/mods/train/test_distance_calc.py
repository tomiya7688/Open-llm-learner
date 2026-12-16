"""distance_calc の試験。"""

import unittest

from distance_calc import haversine_km

# 東京駅付近と大阪駅付近（大圏距離は約 403 km）
_TOKYO = (35.6812, 139.7671)
_OSAKA = (34.7025, 135.4959)


class TestDistanceCalc(unittest.TestCase):
    # 既知の二地点の距離が誤差の範囲に入る
    def test_既知の二地点の距離が誤差の範囲に入る(self):
        # 東京と大阪の距離は約 403 km
        d = haversine_km(_TOKYO, _OSAKA)
        self.assertAlmostEqual(d, 403.0, delta=1.0)

    # 同じ地点の距離は 0 になる
    def test_同じ地点の距離は0になる(self):
        self.assertAlmostEqual(haversine_km(_TOKYO, _TOKYO), 0.0, places=9)

    # 距離は入れ替えても同じになる
    def test_距離は入れ替えても同じになる(self):
        self.assertAlmostEqual(haversine_km(_TOKYO, _OSAKA), haversine_km(_OSAKA, _TOKYO), places=9)

    # 赤道上の経度 1 度は約 111.2 km になる
    def test_赤道上の経度1度は約111kmになる(self):
        d = haversine_km((0.0, 0.0), (0.0, 1.0))
        self.assertAlmostEqual(d, 111.19, delta=0.1)

    # 不正な入力は ValueError で拒否する
    def test_不正な入力はValueErrorで拒否する(self):
        bad_cases = [
            ((91.0, 0.0), (0.0, 0.0)),        # 緯度が範囲外
            ((0.0, 181.0), (0.0, 0.0)),       # 経度が範囲外
            ((float("nan"), 0.0), (0.0, 0.0)),  # 有限でない値
            ((True, 0.0), (0.0, 0.0)),        # bool は数値として扱わない
            ((0.0,), (0.0, 0.0)),             # 組の長さが違う
            ("35,139", (0.0, 0.0)),           # 組ではない
            ((0.0, 0.0), (0.0, "1")),         # 数値でない要素
        ]
        for a, b in bad_cases:
            with self.subTest(a=a, b=b):
                with self.assertRaises(ValueError):
                    haversine_km(a, b)


if __name__ == "__main__":
    unittest.main()
