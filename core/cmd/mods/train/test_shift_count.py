# shift_count（U4721）の試験。標準ライブラリの unittest だけを使う。
# {"責務":{"module":"夜勤の回数集計と拒否する入力を試験する"}}
import unittest

from shift_count import shift_counts


class ShiftCountTest(unittest.TestCase):
    # {"責務":{"ShiftCountTest":"shift_counts の集計結果と拒否する入力を試験する"}}

    # 試験名: 勤務の記録を日付順に読み、夜勤の回数と休みの日数を数える
    def test_counts_night_shifts_and_days_off_in_date_order(self):
        # 順番がばらばらでも、夜勤二回と休み一日を数える
        records = [
            ("2026-03-03", "休み"),
            ("2026-03-01", "夜勤"),
            ("2026-03-02", "日勤"),
            ("2026-03-04", "夜勤"),
        ]
        self.assertEqual(shift_counts(records), {"night_shifts": 2, "days_off": 1})

    # 日勤だけの記録では夜勤も休みも 0 回になる
    def test_day_shifts_are_not_counted(self):
        records = [("2026-03-01", "日勤"), ("2026-03-02", "日勤")]
        self.assertEqual(shift_counts(records), {"night_shifts": 0, "days_off": 0})

    # 空の一覧は拒否する
    def test_rejects_empty_records(self):
        with self.assertRaises(ValueError):
            shift_counts([])

    # 不正な日付、未知の勤務の種類、同じ日付の重複は拒否する
    def test_rejects_invalid_or_duplicated_records(self):
        with self.assertRaises(ValueError):
            shift_counts([("2026-02-30", "夜勤")])
        with self.assertRaises(ValueError):
            shift_counts([("2026-03-01", "早番")])
        with self.assertRaises(ValueError):
            shift_counts([("2026-03-01", "夜勤"), ("2026-03-01", "休み")])

    # 記録の形が (日付, 勤務の種類) の組でない時は拒否する
    def test_rejects_malformed_rows(self):
        with self.assertRaises(ValueError):
            shift_counts(["2026-03-01"])
        with self.assertRaises(ValueError):
            shift_counts([(20260301, "夜勤")])
