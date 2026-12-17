# box_count_for_move（U5513）の試験。標準ライブラリの unittest だけを使う。
# {"責務":{"module":"引っ越しの箱の数の計算と、拒否する入力を試験する"}}
import unittest

from box_count_for_move import box_count_for_move


class BoxCountForMoveTest(unittest.TestCase):
    # {"責務":{"BoxCountForMoveTest":"box_count_for_move の箱の数と拒否する入力を試験する"}}

    # 試験名: 荷物 ÷ 箱 × 1.2 を切り上げた箱の数を返す
    def test_ceil_of_volume_over_box_times_margin(self):
        # 60 ÷ 20 × 1.2 = 3.6 なので 4 箱
        self.assertEqual(box_count_for_move(60, 20), 4)
        # 10 ÷ 5 × 1.2 = 2.4 なので 3 箱
        self.assertEqual(box_count_for_move(10, 5), 3)
        # 荷物と箱が同じ容積でも余裕の 1.2 倍で 2 箱
        self.assertEqual(box_count_for_move(30, 30), 2)

    # 試験名: 負の値・0・範囲外・有限でない値は ValueError
    def test_out_of_range_or_invalid_raises(self):
        # 荷物が 0 と負の値
        with self.assertRaises(ValueError):
            box_count_for_move(0, 20)
        with self.assertRaises(ValueError):
            box_count_for_move(-5, 20)
        # 荷物の上限を超える値と、箱の上限を超える値
        with self.assertRaises(ValueError):
            box_count_for_move(5001, 20)
        with self.assertRaises(ValueError):
            box_count_for_move(60, 201)
        # 無限大と bool
        with self.assertRaises(ValueError):
            box_count_for_move(float("inf"), 20)
        with self.assertRaises(ValueError):
            box_count_for_move(True, 20)

    # 試験名: 結果は整数の箱の数で返る
    def test_result_is_int_count(self):
        # 戻り値の型は int で、表示は箱の数（個）として読める
        count = box_count_for_move(100, 25)
        self.assertIsInstance(count, int)
        self.assertEqual(count, 5)


if __name__ == "__main__":
    unittest.main()
