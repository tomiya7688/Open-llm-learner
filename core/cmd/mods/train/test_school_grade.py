#!/usr/bin/env python3
# 生まれた日からの学年（U4307）の試験: 四月一日と四月二日の生まれで学年の境目を返すことと、不正な日付で ValueError になること。
# {"責務":{"SchoolGradeTest":"school_grade.school_grade が四月二日を境にした学年を返し、不正な日付を ValueError にすることを確かめる"},
#  "処理":["四月一日と四月二日の生まれの学年の境目を確かめる","学年度の切り替わり（四月一日）を確かめる","不正な日付を確かめる"],
#  "引数":[],"戻り値":[],"副作用":{}}
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import school_grade  # noqa: E402


class SchoolGradeTest(unittest.TestCase):
    # {"責務":{"SchoolGradeTest":"学年の算出の試験"},"処理":["返り値と例外を確かめる"],"引数":[],"戻り値":[],"副作用":{}}

    def test_四月一日と四月二日の生まれで学年の境目を返す(self):
        # 2010-04-02 生まれは 2017 年度に一年生、2010-04-01 生まれは二年生
        self.assertEqual(school_grade.school_grade("2010-04-02", "2017-03-31"), 1)
        self.assertEqual(school_grade.school_grade("2010-04-01", "2017-03-31"), 2)
        self.assertEqual(school_grade.school_grade("2011-04-01", "2017-03-31"), 1)

    def test_学年度は四月一日に切り替わる(self):
        self.assertEqual(school_grade.school_grade("2010-04-02", "2017-04-01"), 2)
        self.assertEqual(school_grade.school_grade("2010-04-02", "2017-03-31"), 1)

    def test_入学前の値は零以下になる(self):
        # 2017-06-01 生まれは 2023 年度に入学するので、2017 年度の学年は -5
        self.assertEqual(school_grade.school_grade("2017-06-01", "2017-04-01"), -5)

    def test_不正な日付はValueErrorにする(self):
        with self.assertRaises(ValueError):
            school_grade.school_grade("2010-02-30", "2017-04-01")
        with self.assertRaises(ValueError):
            school_grade.school_grade("2010/04/02", "2017-04-01")
        with self.assertRaises(ValueError):
            school_grade.school_grade("2010-04-02", None)


if __name__ == "__main__":
    unittest.main()
