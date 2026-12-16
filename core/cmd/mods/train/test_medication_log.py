"""medication_log の試験（U4201）。"""

import unittest

from medication_log import missed_doses


class MedicationLogTest(unittest.TestCase):
    # 試験: 飲み忘れの時刻だけを返す
    def test_飲み忘れの時刻だけを返す(self):
        # 予定は朝・昼・夜、飲んだのは朝と夜だけ
        result = missed_doses(
            ["08:00", "12:30", "20:00"],
            ["2026-12-16 08:00", "2026-12-16 20:00"],
            "2026-12-16",
        )
        self.assertEqual(result, ["12:30"])

    # 試験: 他の日の記録は今日の飲んだこととして数えない
    def test_他の日の記録は数えない(self):
        result = missed_doses(["08:00"], ["2026-12-15 08:00"], "2026-12-16")
        self.assertEqual(result, ["08:00"])

    # 試験: 全部飲んだ場合は空の一覧を返す
    def test_全部飲んだら空の一覧(self):
        result = missed_doses(["08:00"], ["2026-12-16 08:00"], "2026-12-16")
        self.assertEqual(result, [])

    # 試験: 時刻の形式が不正なら ValueError
    def test_時刻の形式が不正ならValueError(self):
        with self.assertRaises(ValueError):
            missed_doses(["8:00"], [], "2026-12-16")
        with self.assertRaises(ValueError):
            missed_doses(["25:00"], [], "2026-12-16")

    # 試験: 日付が実在しないなら ValueError
    def test_日付が不正ならValueError(self):
        with self.assertRaises(ValueError):
            missed_doses(["08:00"], [], "2026-02-30")

    # 試験: 記録の区切りが不正なら ValueError
    def test_記録の形式が不正ならValueError(self):
        with self.assertRaises(ValueError):
            missed_doses(["08:00"], ["2026-12-16T08:00"], "2026-12-16")


if __name__ == "__main__":
    unittest.main()
