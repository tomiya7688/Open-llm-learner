# meeting_time_before（U5508）の試験。標準ライブラリの unittest だけを使う。
# {"責務":{"module":"集合時刻の逆算、0 時を跨ぐ計算、拒否する入力、結果の型と表示を試験する"}}
import unittest

from meeting_time_before import meeting_time_before


class MeetingTimeBeforeTest(unittest.TestCase):
    # {"責務":{"MeetingTimeBeforeTest":"meeting_time_before の計算結果、拒否する入力、結果の型と表示を試験する"}}

    # 試験名: 集合 = 到着 − (移動 + 準備) 分を 1440 で割った余りを HH:MM で返す
    def test_meeting_time_formula(self):
        # 10:00 の 45 分前（30 + 15）は 09:15
        self.assertEqual(meeting_time_before("10:00", 30, 15), "09:15")
        # 移動と準備が 0 分なら到着と同じ時刻
        self.assertEqual(meeting_time_before("12:00", 0, 0), "12:00")
        # 0 時を跨ぐ時は前日の時刻になる（00:10 の 30 分前は 23:40）
        self.assertEqual(meeting_time_before("00:10", 30, 0), "23:40")
        # 720 + 720 分（24 時間）を引くと同じ時刻に戻る
        self.assertEqual(meeting_time_before("08:00", 720, 720), "08:00")

    # 試験名: 負の値や範囲外の入力は ValueError
    def test_rejects_out_of_range(self):
        with self.assertRaises(ValueError):
            meeting_time_before("24:00", 0, 0)
        with self.assertRaises(ValueError):
            meeting_time_before("10:60", 0, 0)
        with self.assertRaises(ValueError):
            meeting_time_before("10:00", -1, 0)
        with self.assertRaises(ValueError):
            meeting_time_before("10:00", 0, 721)
        with self.assertRaises(ValueError):
            meeting_time_before("9:00", 0, 0)

    # 試験名: 整数でない入力は ValueError（真偽値も拒否する）
    def test_rejects_non_integer_minutes(self):
        with self.assertRaises(ValueError):
            meeting_time_before("10:00", "15", 0)
        with self.assertRaises(ValueError):
            meeting_time_before("10:00", 10.5, 0)
        with self.assertRaises(ValueError):
            meeting_time_before("10:00", True, 0)

    # 試験名: 結果は HH:MM の文字列で、時と分は 2 桁
    def test_result_type_and_display(self):
        meeting = meeting_time_before("10:00", 30, 15)
        self.assertIsInstance(meeting, str)
        self.assertEqual(meeting, "09:15")
        self.assertEqual(meeting_time_before("00:10", 30, 0), "23:40")


if __name__ == "__main__":
    unittest.main()
