# paid_leave_left（U4605）の試験。標準ライブラリの unittest だけを使う。
# {"責務":{"module":"付与された有給休暇の日数から残りの日数を求める関数の計算結果と拒否する入力を試験する"}}
import unittest

from paid_leave_left import paid_leave_remaining


class PaidLeaveRemainingTest(unittest.TestCase):
    # {"責務":{"PaidLeaveRemainingTest":"paid_leave_remaining の計算結果と拒否する入力を試験する"}}

    # 試験名: 付与から使用を引き、負の値を拒否する
    def test_subtracts_used_from_granted(self):
        self.assertEqual(paid_leave_remaining(20, 5), 15)
        self.assertEqual(paid_leave_remaining(20, 20), 0)
        # 小数が混じる時は小数で返す（半日休暇など）
        self.assertEqual(paid_leave_remaining(10, 2.5), 7.5)

    # 使った日数が付与日数を超える時は ValueError
    def test_rejects_used_more_than_granted(self):
        with self.assertRaises(ValueError):
            paid_leave_remaining(10, 11)

    # 負の日数、数値でない日数、bool の時は ValueError
    def test_rejects_invalid_days(self):
        with self.assertRaises(ValueError):
            paid_leave_remaining(-1, 0)
        with self.assertRaises(ValueError):
            paid_leave_remaining(10, -1)
        with self.assertRaises(ValueError):
            paid_leave_remaining("10", 1)
        with self.assertRaises(ValueError):
            paid_leave_remaining(True, 0)


if __name__ == "__main__":
    unittest.main()
