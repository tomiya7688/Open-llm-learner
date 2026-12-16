#!/usr/bin/env python3
# 法事の日取り（U4309）の試験: 年数の後の同じ月日を返し、二月二十九日は二月二十八日にすることと、不正な入力で ValueError になること。
# {"責務":{"MemorialDateTest":"memorial_date.next_memorial が同じ月日を返し、閏日を補正し、不正な入力を ValueError にすることを確かめる"},
#  "処理":["年数の後の同じ月日を確かめる","二月二十九日の補正を確かめる","不正な入力を確かめる"],
#  "引数":[],"戻り値":[],"副作用":{}}
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import memorial_date  # noqa: E402


class MemorialDateTest(unittest.TestCase):
    # {"責務":{"MemorialDateTest":"法事の日取りの試験"},"処理":["返り値と例外を確かめる"],"引数":[],"戻り値":[],"副作用":{}}

    def test_年数の後の同じ月日を返す(self):
        self.assertEqual(memorial_date.next_memorial("2020-07-15", 3), "2023-07-15")
        self.assertEqual(memorial_date.next_memorial("2020-07-15", 7), "2027-07-15")

    def test_二月二十九日は二月二十八日にする(self):
        # 2024 は閏年、2025 は閏年でない
        self.assertEqual(memorial_date.next_memorial("2024-02-29", 1), "2025-02-28")
        self.assertEqual(memorial_date.next_memorial("2024-02-29", 4), "2028-02-29")

    def test_不正な入力はValueErrorにする(self):
        with self.assertRaises(ValueError):
            memorial_date.next_memorial("2023-02-29", 1)
        with self.assertRaises(ValueError):
            memorial_date.next_memorial("2020-07-15", 0)
        with self.assertRaises(ValueError):
            memorial_date.next_memorial("2020-07-15", 1.5)
        with self.assertRaises(ValueError):
            memorial_date.next_memorial("2020-07-15", True)
        with self.assertRaises(ValueError):
            memorial_date.next_memorial("2020年7月15日", 3)


if __name__ == "__main__":
    unittest.main()
