import unittest

from deadline_days import deadline_counts


# {
#   "責務": {"TestDeadlineCounts": "deadline_counts の残り日数と営業日、拒否条件を確かめる"},
#   "処理": ["同じ日・未来・過去の数え方を確かめる", "土日と休日の除き方を確かめる", "不正な日付と休日の拒否を確かめる"]
# }
class TestDeadlineCounts(unittest.TestCase):

    # {
    #   "責務": {"test_same_day_is_zero": "締め切りが今日なら両方 0 になる"},
    #   "処理": ["同じ日を入れる", "0 と 0 になることを確かめる"],
    #   "引数": {},
    #   "戻り値": []
    # }
    def test_same_day_is_zero(self):
        self.assertEqual(
            deadline_counts("2026-12-15", "2026-12-15", []),
            {"calendar_days": 0, "business_days": 0},
        )

    # {
    #   "責務": {"test_future_weekdays": "平日だけの未来の締め切りを数える"},
    #   "処理": ["火曜から木曜までを数える", "暦 3 日、営業 3 日になることを確かめる"],
    #   "引数": {},
    #   "戻り値": []
    # }
    def test_future_weekdays(self):
        # 2026-12-15 は火曜日
        self.assertEqual(
            deadline_counts("2026-12-15", "2026-12-17", []),
            {"calendar_days": 2, "business_days": 2},
        )

    # {
    #   "責務": {"test_weekend_is_excluded": "土日を営業日から除く"},
    #   "処理": ["金曜から翌週月曜までを数える", "暦 3 日、営業 1 日になることを確かめる"],
    #   "引数": {},
    #   "戻り値": []
    # }
    def test_weekend_is_excluded(self):
        # 2026-12-18 は金曜日、2026-12-21 は月曜日（土日を含む）
        self.assertEqual(
            deadline_counts("2026-12-18", "2026-12-21", []),
            {"calendar_days": 3, "business_days": 1},
        )

    # {
    #   "責務": {"test_holiday_is_excluded": "休日の列に入る平日を営業日から除く"},
    #   "処理": ["火曜から金曜までを数え、水曜を休日にする", "営業 2 日になることを確かめる"],
    #   "引数": {},
    #   "戻り値": []
    # }
    def test_holiday_is_excluded(self):
        result = deadline_counts("2026-12-15", "2026-12-18", ["2026-12-16"])
        self.assertEqual(result, {"calendar_days": 3, "business_days": 2})

    # {
    #   "責務": {"test_holiday_on_weekend_not_double_counted": "土日と重なる休日は一度だけ除く"},
    #   "処理": ["土曜の休日を入れる", "営業日数が変わらないことを確かめる"],
    #   "引数": {},
    #   "戻り値": []
    # }
    def test_holiday_on_weekend_not_double_counted(self):
        # 2026-12-19 は土曜日
        result = deadline_counts("2026-12-18", "2026-12-21", ["2026-12-19"])
        self.assertEqual(result, {"calendar_days": 3, "business_days": 1})

    # {
    #   "責務": {"test_past_deadline_is_negative": "締め切りが前なら両方の数を負にする"},
    #   "処理": ["前の日の締め切りを入れる", "同じ範囲の数を符号を変えて返すことを確かめる"],
    #   "引数": {},
    #   "戻り値": []
    # }
    def test_past_deadline_is_negative(self):
        # 範囲は 2026-12-15（火）だけ
        self.assertEqual(
            deadline_counts("2026-12-15", "2026-12-14", []),
            {"calendar_days": -1, "business_days": -1},
        )
        # 範囲は 2026-12-14（月）から 2026-12-15（火）まで（前へ 2 日）
        self.assertEqual(
            deadline_counts("2026-12-15", "2026-12-13", []),
            {"calendar_days": -2, "business_days": -2},
        )

    # {
    #   "責務": {"test_past_deadline_with_weekend_and_holiday": "過去の締め切りでも土日と休日を除いて負の営業日を数える"},
    #   "処理": ["月曜から木曜へ戻る範囲に土日と休日を含める", "符号が負で営業日が正しいことを確かめる"],
    #   "引数": {},
    #   "戻り値": []
    # }
    def test_past_deadline_with_weekend_and_holiday(self):
        # 今日 2026-12-16（水）、締め切り 2026-12-12（土）、範囲は 12-13（日）〜12-16（水）
        # 範囲内の営業日は 12-14（月）と 12-16（水）。12-15（火）は休日、12-13（日）は日曜
        result = deadline_counts("2026-12-16", "2026-12-12", ["2026-12-15"])
        self.assertEqual(result, {"calendar_days": -4, "business_days": -2})

    # {
    #   "責務": {"test_rejects_bad_date_shape": "YYYY-MM-DD の形でない日付を拒否する"},
    #   "処理": ["スラッシュ区切り、桁の違う日付、時刻付きを入れる", "ValueError になることを確かめる"],
    #   "引数": {},
    #   "戻り値": []
    # }
    def test_rejects_bad_date_shape(self):
        for bad in ["2026/12/15", "20261215", "2026-1-5", "2026-12-15T00:00", " 2026-12-15", None]:
            with self.subTest(value=bad):
                with self.assertRaises(ValueError):
                    deadline_counts(bad, "2026-12-20", [])
                with self.assertRaises(ValueError):
                    deadline_counts("2026-12-15", bad, [])

    # {
    #   "責務": {"test_rejects_nonexistent_date": "存在しない日付を拒否する"},
    #   "処理": ["2 月 30 日と 13 月を入れる", "ValueError になることを確かめる"],
    #   "引数": {},
    #   "戻り値": []
    # }
    def test_rejects_nonexistent_date(self):
        with self.assertRaises(ValueError):
            deadline_counts("2026-02-30", "2026-12-20", [])
        with self.assertRaises(ValueError):
            deadline_counts("2026-12-15", "2026-13-01", [])

    # {
    #   "責務": {"test_rejects_bad_holidays": "休日が列でない場合と、休日の日付が不正な場合を拒否する"},
    #   "処理": ["休日に文字列と数値を入れる", "不正な休日の要素を入れる", "ValueError になることを確かめる"],
    #   "引数": {},
    #   "戻り値": []
    # }
    def test_rejects_bad_holidays(self):
        with self.assertRaises(ValueError):
            deadline_counts("2026-12-15", "2026-12-20", "2026-12-16")
        with self.assertRaises(ValueError):
            deadline_counts("2026-12-15", "2026-12-20", 5)
        with self.assertRaises(ValueError):
            deadline_counts("2026-12-15", "2026-12-20", ["2026-02-30"])


    # 締め切りが今日と同じ日で、その日が休日や土曜でも両方 0 のままになることを確かめる
    def test_same_day_on_holiday_or_weekend_is_zero(self):
        # 2026-12-19 は土曜日
        self.assertEqual(
            deadline_counts("2026-12-19", "2026-12-19", ["2026-12-19"]),
            {"calendar_days": 0, "business_days": 0},
        )

    # 締め切りが過去で、範囲が土日をまたぐ場合に、負の符号で営業日を数えることを確かめる
    def test_past_deadline_across_weekend(self):
        # 範囲は 2026-12-20（日）と 2026-12-21（月）。営業日は月曜の 1 日だけ
        self.assertEqual(
            deadline_counts("2026-12-21", "2026-12-19", []),
            {"calendar_days": -2, "business_days": -1},
        )

    # 金曜から翌週の金曜までの 7 日間で、土日の 2 日を除いて 5 営業日になることを確かめる
    def test_week_spanning_full_week(self):
        self.assertEqual(
            deadline_counts("2026-12-18", "2026-12-25", []),
            {"calendar_days": 7, "business_days": 5},
        )

    # 休日の列が空（list も tuple も）なら休日は無いものとして数えることを確かめる
    def test_empty_holiday_sequences(self):
        expected = {"calendar_days": 2, "business_days": 2}
        self.assertEqual(deadline_counts("2026-12-15", "2026-12-17", []), expected)
        self.assertEqual(deadline_counts("2026-12-15", "2026-12-17", ()), expected)

    # うるう年の 2 月 29 日は、うるう年なら有効、平年なら拒否されることを確かめる
    def test_leap_day_validity(self):
        # 2028 年はうるう年。2028-02-29 は火曜日
        self.assertEqual(
            deadline_counts("2028-02-28", "2028-02-29", []),
            {"calendar_days": 1, "business_days": 1},
        )
        # 2026 年は平年なので 2026-02-29 は存在しない
        with self.assertRaises(ValueError):
            deadline_counts("2026-02-29", "2026-12-20", [])
        with self.assertRaises(ValueError):
            deadline_counts("2026-12-15", "2026-02-29", [])


if __name__ == "__main__":
    unittest.main()
