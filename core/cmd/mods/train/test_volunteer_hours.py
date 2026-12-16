#!/usr/bin/env python3
# ボランティアの参加時間の合計（U4418）の試験。分の合計、小数第一位への丸め、負の値の拒否を確かめる。
# {"責務":{"VolunteerHoursTest":"分の合計と時間への換算、入力の検査を確かめる"},
#  "処理":["分の合計を時間にし、小数第一位で返す","負の値を ValueError にする","組の形と日付の不正を ValueError にする"],
#  "引数":[],"戻り値":[],"副作用":{"ファイル":"なし","ネットワーク":"なし"}}
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import volunteer_hours  # noqa: E402


class VolunteerHoursTest(unittest.TestCase):
    # {"責務":{"test_分の合計を時間にし、小数第一位で返す":"135 分が 2.3 時間になることを確かめる"},
    #  "処理":["90 分と 45 分の合計 135 分を 2.25 時間とし、四捨五入して 2.3 を確かめる","60 分が 1.0 時間になることを確かめる"],
    #  "引数":{"self":"unittest のテストケース"},"戻り値":{},"副作用":{"ファイル":"なし","ネットワーク":"なし"}}
    def test_分の合計を時間にし_小数第一位で返す(self):
        self.assertEqual(volunteer_hours.total_hours([("2026-01-01", 90), ("2026-01-02", 45)]), 2.3)
        self.assertEqual(volunteer_hours.total_hours([("2026-01-01", 60)]), 1.0)

    # {"責務":{"test_負の値を拒否する":"負の参加時間が ValueError になることを確かめる"},
    #  "処理":["負の分を含む一覧を渡し、ValueError を確かめる"],
    #  "引数":{"self":"unittest のテストケース"},"戻り値":{},"副作用":{"ファイル":"なし","ネットワーク":"なし"}}
    def test_負の値を拒否する(self):
        with self.assertRaises(ValueError):
            volunteer_hours.total_hours([("2026-01-01", -10)])

    # {"責務":{"test_組の形と日付の不正を拒否する":"不正な日付や組の形が ValueError になることを確かめる"},
    #  "処理":["存在しない日付と三要素の組を渡し、ValueError を確かめる"],
    #  "引数":{"self":"unittest のテストケース"},"戻り値":{},"副作用":{"ファイル":"なし","ネットワーク":"なし"}}
    def test_組の形と日付の不正を拒否する(self):
        with self.assertRaises(ValueError):
            volunteer_hours.total_hours([("2026-02-30", 10)])
        with self.assertRaises(ValueError):
            volunteer_hours.total_hours([("2026-01-01", 10, 1)])


if __name__ == "__main__":
    unittest.main()
