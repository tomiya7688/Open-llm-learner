# work_hours（U4403）の試験。標準ライブラリの unittest だけを使う。
# {"責務":{"module":"勤務時間の合計、日またぎ、休憩の検査を試験する"}}
import unittest

from work_hours import total_work_minutes


class TotalWorkMinutesTest(unittest.TestCase):
    # {"責務":{"TotalWorkMinutesTest":"total_work_minutes の計算結果と拒否する入力を試験する"}}

    # 試験名: 日をまたぐ退勤は翌日として計算し、休憩を引く
    def test_overnight_shift_minus_break(self):
        # 22:00 出勤、翌 02:00 退勤は 240 分。休憩 30 分を引くと 210 分
        self.assertEqual(total_work_minutes("22:00", "02:00", [30]), 210)

    # 同じ時刻の出勤と退勤は 0 分として扱う
    def test_same_time_is_zero(self):
        self.assertEqual(total_work_minutes("09:00", "09:00", []), 0)

    # 日中の勤務は差をそのまま求め、休憩は複数の値を合計して引く
    def test_daytime_shift_with_several_breaks(self):
        self.assertEqual(total_work_minutes("09:00", "18:00", [15, 45]), 480)

    # 休憩が勤務時間より長い時は拒否する
    def test_rejects_break_longer_than_work(self):
        with self.assertRaises(ValueError):
            total_work_minutes("09:00", "10:00", [61])

    # 時刻の形式が不正、範囲外、休憩の値が負や整数でない時は拒否する
    def test_rejects_bad_time_and_breaks(self):
        with self.assertRaises(ValueError):
            total_work_minutes("9:00", "18:00", [])
        with self.assertRaises(ValueError):
            total_work_minutes("24:00", "18:00", [])
        with self.assertRaises(ValueError):
            total_work_minutes("09:00", "18:60", [])
        with self.assertRaises(ValueError):
            total_work_minutes("09:00", "18:00", [-5])
        with self.assertRaises(ValueError):
            total_work_minutes("09:00", "18:00", [10.5])


if __name__ == "__main__":
    unittest.main()
