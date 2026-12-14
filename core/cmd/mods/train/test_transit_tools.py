# 乗換案内（U2702）の試験。標準ライブラリの unittest だけを使う。
# 便の表は手計算できる小さいものにし、乗換の最低時間の境界（ちょうど乗れること、一分足りず乗れないこと）を確かめる。
# {"責務":{"module":"最早到着の経路・乗換の境界・出発時刻の境界・不正入力の拒否を確かめる"},
#  "処理":["乗換の最低時間のちょうど・一分足りない境界を確かめる","経路が無い場合は None になることを確かめる","出発時刻の境界と同地点の扱いを確かめる","不正な便・引数が ValueError になることを確かめる"],
#  "引数":{},"戻り値":{},"副作用":{"ファイル":"なし","ネットワーク":"なし"}}
import copy
import unittest

import transit_tools as tt

# 手計算用の便の表（分は 0 始まり）
# t0: 東→中 0〜10 ／ t1: 中→西 15〜25（乗換 5 でちょうど乗れる）
# t2: 中→西 14〜22（乗換 5 では一分足りない。乗換 4 なら乗れる）
# t3: 東→西 30〜60（直通の遅い便）
T0 = {"from": "東", "to": "中", "dep": 0, "arr": 10}
T1 = {"from": "中", "to": "西", "dep": 15, "arr": 25}
T2 = {"from": "中", "to": "西", "dep": 14, "arr": 22}
T3 = {"from": "東", "to": "西", "dep": 30, "arr": 60}


# {"責務":{"_trips":"試験用の便の一覧を新しい list で返す（個別の試験で書き換えても混ざらないように）"},
#  "処理":["T0 から T3 の dict を複製して並べる"],
#  "引数":{},"戻り値":"便の list",
#  "エラー":{},"補足":"呼び出すたびに新しい dict を作る。"}
def _trips():
    return [copy.deepcopy(T0), copy.deepcopy(T1), copy.deepcopy(T2), copy.deepcopy(T3)]


# {"責務":{"TransitToolsTest":"earliest_route の経路・乗換の境界・不正入力の拒否を検査する unittest の試験群"}}
class TransitToolsTest(unittest.TestCase):

    # {"責務":{"test_transfer_exactly_min_can_board":"到着後ちょうど transfer_min 分の便に乗れることを確かめる"}}
    def test_transfer_exactly_min_can_board(self):
        # 乗換 5: t0 が 10 に着き、t1 の 15 は 10+5 でちょうど乗れる。t2 の 14 は乗れない
        route, arr = tt.earliest_route(_trips(), "東", "西", 0, transfer_min=5)
        self.assertEqual(route, [T0, T1])
        self.assertEqual(arr, 25)

    # {"責務":{"test_transfer_one_minute_short_cannot_board":"乗換が一分足りないと、その便に乗れないことを確かめる"}}
    def test_transfer_one_minute_short_cannot_board(self):
        # 乗換 5 で t2（14）だけを使う経路は、10+5=15 より早いので使えない
        trips = [copy.deepcopy(T0), copy.deepcopy(T2)]
        self.assertIsNone(tt.earliest_route(trips, "東", "西", 0, transfer_min=5))
        # 乗換 4 なら 10+4=14 でちょうど乗れる
        route, arr = tt.earliest_route(trips, "東", "西", 0, transfer_min=4)
        self.assertEqual(route, [T0, T2])
        self.assertEqual(arr, 22)

    # {"責務":{"test_smaller_transfer_prefers_earlier_arrival":"乗換が短いと、より早く着く便を選ぶことを確かめる"}}
    def test_smaller_transfer_prefers_earlier_arrival(self):
        # 乗換 4 では t2（14〜22）に乗れて、t1（25）より早く着く
        route, arr = tt.earliest_route(_trips(), "東", "西", 0, transfer_min=4)
        self.assertEqual(route, [T0, T2])
        self.assertEqual(arr, 22)

    # {"責務":{"test_long_transfer_falls_back_to_direct":"乗換が長すぎると、直通の便を選ぶことを確かめる"}}
    def test_long_transfer_falls_back_to_direct(self):
        # 乗換 6: t1 も t2 も乗れない。直通の t3（30〜60）が残る
        route, arr = tt.earliest_route(_trips(), "東", "西", 0, transfer_min=6)
        self.assertEqual(route, [T3])
        self.assertEqual(arr, 60)

    # {"責務":{"test_default_transfer_is_zero":"乗換の既定値が 0 であることを確かめる"}}
    def test_default_transfer_is_zero(self):
        # 乗換 0: t0 の到着 10 のあと、t2 の 14 には乗れる。t1 の 15 より早く 22 に着く
        route, arr = tt.earliest_route(_trips(), "東", "西", 0)
        self.assertEqual(route, [T0, T2])
        self.assertEqual(arr, 22)

    # {"責務":{"test_departure_exact_boundary":"出発時刻ちょうどの便に乗れ、一分前の便には乗れないことを確かめる"}}
    def test_departure_exact_boundary(self):
        trips = [{"from": "東", "to": "西", "dep": 4, "arr": 9}]
        # 出発 5 では dep 4 の便に乗れない
        self.assertIsNone(tt.earliest_route(trips, "東", "西", 5))
        # 出発 4 ならちょうど乗れる
        route, arr = tt.earliest_route(trips, "東", "西", 4)
        self.assertEqual(route, trips)
        self.assertEqual(arr, 9)

    # {"責務":{"test_no_route_returns_none":"目的地へ行く便が無いとき None になることを確かめる"}}
    def test_no_route_returns_none(self):
        self.assertIsNone(tt.earliest_route(_trips(), "東", "北", 0))

    # {"責務":{"test_same_origin_and_dest":"出発地と到着地が同じとき、便を使わず出発時刻を返すことを確かめる"}}
    def test_same_origin_and_dest(self):
        self.assertEqual(tt.earliest_route(_trips(), "東", "東", 7), ([], 7))

    # {"責務":{"test_empty_trips_returns_none":"便が空のとき None になることを確かめる"}}
    def test_empty_trips_returns_none(self):
        self.assertIsNone(tt.earliest_route([], "東", "西", 0))

    # {"責務":{"test_route_copies_trip_dicts":"返す経路が入力の便の dict と別の物であることを確かめる"}}
    def test_route_copies_trip_dicts(self):
        trips = _trips()
        route, _ = tt.earliest_route(trips, "東", "西", 0, transfer_min=5)
        route[0]["dep"] = 999
        self.assertEqual(trips[0]["dep"], 0)

    # {"責務":{"test_reversed_times_rejected":"到着が出発より前の便が ValueError になることを確かめる"}}
    def test_reversed_times_rejected(self):
        trips = [{"from": "東", "to": "西", "dep": 10, "arr": 9}]
        with self.assertRaises(ValueError):
            tt.earliest_route(trips, "東", "西", 0)

    # {"責務":{"test_negative_time_rejected":"負の時刻や負の乗換時間が ValueError になることを確かめる"}}
    def test_negative_time_rejected(self):
        with self.assertRaises(ValueError):
            tt.earliest_route([{"from": "東", "to": "西", "dep": -1, "arr": 3}], "東", "西", 0)
        with self.assertRaises(ValueError):
            tt.earliest_route(_trips(), "東", "西", -1)
        with self.assertRaises(ValueError):
            tt.earliest_route(_trips(), "東", "西", 0, transfer_min=-1)

    # {"責務":{"test_empty_place_name_rejected":"地点名が空のとき ValueError になることを確かめる"}}
    def test_empty_place_name_rejected(self):
        with self.assertRaises(ValueError):
            tt.earliest_route(_trips(), "", "西", 0)
        with self.assertRaises(ValueError):
            tt.earliest_route(_trips(), "東", "  ", 0)
        bad = _trips()
        bad[0]["to"] = ""
        with self.assertRaises(ValueError):
            tt.earliest_route(bad, "東", "西", 0)

    # {"責務":{"test_bool_and_float_time_rejected":"bool や小数の時刻が ValueError になることを確かめる"}}
    def test_bool_and_float_time_rejected(self):
        with self.assertRaises(ValueError):
            tt.earliest_route(_trips(), "東", "西", True)
        with self.assertRaises(ValueError):
            tt.earliest_route(_trips(), "東", "西", 0, transfer_min=1.5)
        bad = _trips()
        bad[1]["dep"] = 15.0
        with self.assertRaises(ValueError):
            tt.earliest_route(bad, "東", "西", 0)

    # {"責務":{"test_missing_key_rejected":"便に必須の鍵が無いとき ValueError になることを確かめる"}}
    def test_missing_key_rejected(self):
        bad = [{"from": "東", "to": "西", "dep": 0}]
        with self.assertRaises(ValueError):
            tt.earliest_route(bad, "東", "西", 0)

    # {"責務":{"test_trips_must_be_list":"trips が list でないとき ValueError になることを確かめる"}}
    def test_trips_must_be_list(self):
        with self.assertRaises(ValueError):
            tt.earliest_route(None, "東", "西", 0)
        with self.assertRaises(ValueError):
            tt.earliest_route(T0, "東", "西", 0)


if __name__ == "__main__":
    unittest.main()
