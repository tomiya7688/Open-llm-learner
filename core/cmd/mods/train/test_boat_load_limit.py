# boat_load_limit（U5223）の試験。標準ライブラリの unittest だけを使う。
# {"責務":{"module":"積載上限の計算、超過の判定、拒否する入力、結果の形を試験する"}}
import unittest

from boat_load_limit import boat_load_limit


class BoatLoadLimitTest(unittest.TestCase):
    # {"責務":{"BoatLoadLimitTest":"boat_load_limit の計算結果と拒否する入力を試験する"}}

    # 試験名: 定員に平均の重さを掛けた上限から、乗る人と荷物を引く
    def test_subtracts_riders_and_cargo_from_limit(self):
        # 定員 4 人、平均 60 キログラム。上限 240。二人（120）と荷物 30 を引くと残り 90
        result = boat_load_limit(4, 60, 2, 30)
        self.assertEqual(result["残り_kg"], 90)
        self.assertEqual(result["判定"], "積載可")
        # 乗る人が 0 人なら、上限から荷物だけを引く
        result = boat_load_limit(4, 60, 0, 100)
        self.assertEqual(result["残り_kg"], 140)

    # 試験名: 残りが負なら超過と表示する
    def test_negative_remaining_is_overload(self):
        # 定員 3 人、平均 70 キログラム。上限 210。三人（210）と荷物 5 で 5 キログラム超過
        result = boat_load_limit(3, 70, 3, 5)
        self.assertEqual(result["判定"], "超過")
        self.assertLess(result["残り_kg"], 0)
        self.assertEqual(result["残り_kg"], -5)

    # 試験名: 負の値や範囲外の入力は ValueError
    def test_rejects_out_of_range_inputs(self):
        with self.assertRaises(ValueError):
            boat_load_limit(0, 60, 0, 0)
        with self.assertRaises(ValueError):
            boat_load_limit(4, 0, 1, 0)
        with self.assertRaises(ValueError):
            boat_load_limit(4, -60, 1, 0)
        with self.assertRaises(ValueError):
            boat_load_limit(4, 60, -1, 0)
        with self.assertRaises(ValueError):
            boat_load_limit(4, 60, 5, 0)
        with self.assertRaises(ValueError):
            boat_load_limit(4, 60, 1, -1)
        with self.assertRaises(ValueError):
            boat_load_limit(4, 60, 1.5, 0)

    # 試験名: 真偽値や文字列の入力は ValueError
    def test_rejects_non_numeric_inputs(self):
        with self.assertRaises(ValueError):
            boat_load_limit(True, 60, 1, 0)
        with self.assertRaises(ValueError):
            boat_load_limit(4, "60", 1, 0)

    # 試験名: 結果の単位（キログラム）と表示の形を確かめる
    def test_result_shape_is_int_kg_and_judgement(self):
        result = boat_load_limit(4, 62.5, 1, 10.7)
        self.assertEqual(set(result.keys()), {"残り_kg", "判定"})
        self.assertIsInstance(result["残り_kg"], int)
        # 上限 250、一人 62.5、荷物 10.7 で残りは 176.8 から切り捨てて 176
        self.assertEqual(result["残り_kg"], 176)


if __name__ == "__main__":
    unittest.main()
