# route_order の試験。距離の表は手計算で確かめられる小さな値を使う。
# 外部の地図・時刻表・ネットワークは使わない。

import unittest

from route_tools import route_order


# 4地点の距離表（非対称）。start=0 の最近傍法の経路は手計算で 0,1,3,2、合計 2+4+12=18。
DIST4 = [
    [0, 2, 9, 10],
    [1, 0, 6, 4],
    [15, 7, 0, 8],
    [6, 3, 12, 0],
]


# route_order の正常系・境界・不正入力を試験する。
class RouteOrderTest(unittest.TestCase):

    # 手計算した経路と合計に一致することを確かめる（出発 0）。
    def test_nearest_neighbor_hand_computed(self):
        order, total = route_order(DIST4)
        self.assertEqual(order, [0, 1, 3, 2])
        self.assertEqual(total, 18)

    # 出発地点を変えると、その地点から最近傍を辿る（出発 2 は 2,1,0,3、合計 7+1+10=18）。
    def test_start_changes_route(self):
        order, total = route_order(DIST4, start=2)
        self.assertEqual(order, [2, 1, 0, 3])
        self.assertEqual(total, 18)

    # 全地点を一度ずつ訪れ、出発地点が先頭になる。
    def test_every_point_visited_once(self):
        order, _ = route_order(DIST4, start=3)
        self.assertEqual(order[0], 3)
        self.assertEqual(sorted(order), [0, 1, 2, 3])

    # 距離が全て同じ時は、番号の小さい地点から順に進む（同距離の規則）。
    def test_tie_prefers_lower_index(self):
        dist = [[0, 1, 1], [1, 0, 1], [1, 1, 0]]
        order, total = route_order(dist)
        self.assertEqual(order, [0, 1, 2])
        self.assertEqual(total, 2)

    # 地点が一つだけの時は、その一つの列と合計 0 を返す（境界）。
    def test_single_point(self):
        self.assertEqual(route_order([[0]]), ([0], 0))

    # 地点が二つの時は、出発から相手へ進むだけ（境界）。
    def test_two_points(self):
        order, total = route_order([[0, 5], [3, 0]], start=1)
        self.assertEqual(order, [1, 0])
        self.assertEqual(total, 3)

    # 距離が 0 の区間も正しく扱う（境界）。
    def test_zero_distance_allowed(self):
        order, total = route_order([[0, 0], [0, 0]])
        self.assertEqual(order, [0, 1])
        self.assertEqual(total, 0)

    # 小数の距離は、浮動小数の合計として返す。
    def test_float_distances(self):
        order, total = route_order([[0, 1.5], [2.5, 0]])
        self.assertEqual(order, [0, 1])
        self.assertAlmostEqual(total, 1.5)

    # タプルの行でも受け付ける。
    def test_tuple_rows_accepted(self):
        order, total = route_order(((0, 2), (1, 0)))
        self.assertEqual(order, [0, 1])
        self.assertEqual(total, 2)

    # 空の表は不正入力として ValueError。
    def test_empty_matrix_rejected(self):
        with self.assertRaises(ValueError):
            route_order([])

    # 正方でない表（行の長さが違う）は ValueError。
    def test_non_square_rejected(self):
        with self.assertRaises(ValueError):
            route_order([[0, 1], [1]])

    # 行数と列数が合わない表は ValueError。
    def test_rows_not_matching_size_rejected(self):
        with self.assertRaises(ValueError):
            route_order([[0, 1, 2], [1, 0, 2]])

    # 負の距離は ValueError。
    def test_negative_distance_rejected(self):
        with self.assertRaises(ValueError):
            route_order([[0, -1], [1, 0]])

    # 非数（NaN）と無限大は ValueError。
    def test_nan_and_inf_rejected(self):
        with self.assertRaises(ValueError):
            route_order([[0, float("nan")], [1, 0]])
        with self.assertRaises(ValueError):
            route_order([[0, float("inf")], [1, 0]])

    # 文字列や真偽値を距離として渡すと ValueError。
    def test_non_number_rejected(self):
        with self.assertRaises(ValueError):
            route_order([[0, "1"], [1, 0]])
        with self.assertRaises(ValueError):
            route_order([[0, True], [1, 0]])

    # 表そのものが列でない時は ValueError。
    def test_non_sequence_matrix_rejected(self):
        with self.assertRaises(ValueError):
            route_order(None)

    # start が範囲外（負・大きすぎ）は ValueError。
    def test_start_out_of_range_rejected(self):
        with self.assertRaises(ValueError):
            route_order(DIST4, start=4)
        with self.assertRaises(ValueError):
            route_order(DIST4, start=-1)

    # start が整数でない（小数・真偽値）は ValueError。
    def test_start_not_int_rejected(self):
        with self.assertRaises(ValueError):
            route_order(DIST4, start=1.0)
        with self.assertRaises(ValueError):
            route_order(DIST4, start=True)

    # 地点が一つの時、start=1 は範囲外で ValueError（境界）。
    def test_single_point_start_out_of_range(self):
        with self.assertRaises(ValueError):
            route_order([[0]], start=1)


if __name__ == "__main__":
    unittest.main()
