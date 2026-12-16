# walk_time（U4509）の試験。標準ライブラリの unittest だけを使う。
# {"責務":{"module":"歩数から時間を求める計算と、不正な入力の拒否を試験する"}}
import unittest

from walk_time import steps_to_minutes


class StepsToMinutesTest(unittest.TestCase):
    # {"責務":{"StepsToMinutesTest":"steps_to_minutes の計算結果と拒否する入力を試験する"}}

    # 試験名: 歩数を一分あたりの歩数で割り、切り上げる
    def test_divides_and_rounds_up(self):
        # 100 歩を 30 歩/分で割ると 3.33 分なので 4 分
        self.assertEqual(steps_to_minutes(100, 30), 4)
        # 90 歩なら割り切れて 3 分
        self.assertEqual(steps_to_minutes(90, 30), 3)

    # 歩数が 0 なら 0 分
    def test_zero_steps_is_zero_minutes(self):
        self.assertEqual(steps_to_minutes(0, 100), 0)

    # 一分あたりの歩数が 0 以下なら拒否する
    def test_rejects_non_positive_rate(self):
        with self.assertRaises(ValueError):
            steps_to_minutes(100, 0)
        with self.assertRaises(ValueError):
            steps_to_minutes(100, -30)

    # 負や小数の歩数、bool は拒否する
    def test_rejects_invalid_steps(self):
        with self.assertRaises(ValueError):
            steps_to_minutes(-1, 30)
        with self.assertRaises(ValueError):
            steps_to_minutes(10.5, 30)
        with self.assertRaises(ValueError):
            steps_to_minutes(True, 30)


if __name__ == "__main__":
    unittest.main()
