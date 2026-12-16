#!/usr/bin/env python3
# 通院の予定の一覧（U4212）の試験。間隔どおりの日付、閏年をまたぐ日付、入力の拒否を確かめる。
# {"責務":{"ClinicScheduleTest":"通院予定の日付の作り方と入力の検査を確かめる"},
#  "処理":["間隔どおりの日付が並ぶことを見る","閏年をまたぐ日付を見る","不正な入力を ValueError で拒否することを見る"],
#  "引数":[],"戻り値":[],"副作用":{"ファイル":"なし","ネットワーク":"なし"}}
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import clinic_schedule  # noqa: E402


class ClinicScheduleTest(unittest.TestCase):
    # {"責務":{"ClinicScheduleTest":"通院予定の試験をまとめる"},"処理":[],"引数":[],"戻り値":[]}

    # {"責務":{"test_間隔どおりの日付を返す":"二週間ごとの日付が古い順に並ぶことを確かめる"},
    #  "処理":["開始日・二週・三回を渡す","年をまたぐ日付を含む一覧が返ることを見る"],"引数":[],"戻り値":[]}
    def test_間隔どおりの日付を返す(self):
        self.assertEqual(
            clinic_schedule.clinic_visits("2026-12-16", 2, 3),
            ["2026-12-16", "2026-12-30", "2027-01-13"],
        )
        self.assertEqual(clinic_schedule.clinic_visits("2026-12-16", 1, 0), [])

    # {"責務":{"test_閏年をまたぐ日付を正しく返す":"2028年2月の閏日をまたぐ一週間ごとの日付を確かめる"},
    #  "処理":["2028-02-26 から一週間ごとに二回渡す","閏日を含めて日付が進むことを見る"],"引数":[],"戻り値":[]}
    def test_閏年をまたぐ日付を正しく返す(self):
        self.assertEqual(
            clinic_schedule.clinic_visits("2028-02-26", 1, 2),
            ["2028-02-26", "2028-03-04"],
        )

    # {"責務":{"test_不正な入力を拒否する":"形式違い・整数でない週数・範囲外の値を ValueError にすることを確かめる"},
    #  "処理":["各の不正な入力を渡す","ValueError が出ることを見る"],"引数":[],"戻り値":[]}
    def test_不正な入力を拒否する(self):
        with self.assertRaises(ValueError):
            clinic_schedule.clinic_visits("2026/12/16", 2, 3)
        with self.assertRaises(ValueError):
            clinic_schedule.clinic_visits("2026-02-30", 2, 3)
        with self.assertRaises(ValueError):
            clinic_schedule.clinic_visits("2026-12-16", 0, 3)
        with self.assertRaises(ValueError):
            clinic_schedule.clinic_visits("2026-12-16", True, 3)
        with self.assertRaises(ValueError):
            clinic_schedule.clinic_visits("2026-12-16", 2, -1)
        with self.assertRaises(ValueError):
            clinic_schedule.clinic_visits("2026-12-16", 2.0, 3)


if __name__ == "__main__":
    unittest.main()
