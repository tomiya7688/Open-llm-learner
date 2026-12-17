# mowing_minutes（U5414）の試験。標準ライブラリの unittest だけを使う。
# {"責務":{"module":"分数の切り上げ、範囲外の拒否、表示文を試験する"}}
import unittest

from mowing_minutes import mowing_minutes, mowing_minutes_display


class MowingMinutesTest(unittest.TestCase):
    # {"責務":{"MowingMinutesTest":"分数の計算と拒否する入力、表示文を試験する"}}

    # 試験名: 代表的な値を切り上げで求める
    def test_representative_values_round_up(self):
        # 100 ÷ 3.0 = 33.33… → 34 分
        self.assertEqual(mowing_minutes(100, 3.0), 34)
        # 60 ÷ 2.0 = 30 分ちょうど
        self.assertEqual(mowing_minutes(60, 2.0), 30)

    # 試験名: 負の値や範囲外の入力は ValueError
    def test_rejects_out_of_range_and_negative(self):
        with self.assertRaises(ValueError):
            mowing_minutes(-10, 2.0)
        with self.assertRaises(ValueError):
            mowing_minutes(0, 2.0)
        with self.assertRaises(ValueError):
            mowing_minutes(100001, 2.0)
        with self.assertRaises(ValueError):
            mowing_minutes(100, 0.5)
        with self.assertRaises(ValueError):
            mowing_minutes(100, 200.5)
        with self.assertRaises(ValueError):
            mowing_minutes(100, True)

    # 試験名: 結果は整数の分数で、表示文は単位「分」を付ける
    def test_result_is_int_minutes_and_display(self):
        minutes = mowing_minutes(100, 3.0)
        self.assertIsInstance(minutes, int)
        self.assertEqual(mowing_minutes_display(minutes), "34 分")
        self.assertEqual(mowing_minutes_display(0), "0 分")

    # 試験名: 表示文は負の値や整数でない値を拒否する
    def test_display_rejects_bad_minutes(self):
        with self.assertRaises(ValueError):
            mowing_minutes_display(-1)
        with self.assertRaises(ValueError):
            mowing_minutes_display(3.0)


if __name__ == "__main__":
    unittest.main()
