#!/usr/bin/env python3
# 次の受取日の試験: 当日の扱い、周期の進み、不正な入力の拒否。
# {"責務":{"PaydayNextTest":"next_payday が基準の日以降の最初の受取日を返し、不正な入力を拒否することを確かめる"},
#  "処理":["当日・翌月・周期の複数月を確かめる","不正な入力が ValueError になることを確かめる"],
#  "引数":[],"戻り値":[],"副作用":{}}
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from payday_next import next_payday  # noqa: E402


class PaydayNextTest(unittest.TestCase):
    # {"責務":{"PaydayNextTest":"次の受取日の試験"},"処理":["受取日の決定と不正な入力を確かめる"],"引数":[],"戻り値":[],"副作用":{}}

    def test_基準の日が受取日当日なら_その日を返す(self):
        # {"責務":{"test_基準の日が受取日当日なら_その日を返す":"当日を含むことを確かめる"},"処理":["基準の日と受取日が同じ日の結果を求める"],"引数":[],"戻り値":[],"副作用":{}}
        self.assertEqual(next_payday("2026-01-25", 1, 25), "2026-01-25")

    def test_基準の日が受取日を過ぎていれば_翌月の受取日を返す(self):
        # {"責務":{"test_基準の日が受取日を過ぎていれば_翌月の受取日を返す":"翌月へ進むことを確かめる"},"処理":["受取日の後の基準の日を求める"],"引数":[],"戻り値":[],"副作用":{}}
        self.assertEqual(next_payday("2026-01-26", 1, 25), "2026-02-25")

    def test_周期の月数だけ先の受取日を返す(self):
        # {"責務":{"test_周期の月数だけ先の受取日を返す":"二か月周期の進みを確かめる"},"処理":["二か月周期で基準の日の翌日から求める"],"引数":[],"戻り値":[],"副作用":{}}
        self.assertEqual(next_payday("2026-01-26", 2, 25), "2026-03-25")

    def test_年をまたぐ時も正しく進む(self):
        # {"責務":{"test_年をまたぐ時も正しく進む":"十二月から翌年一月へ進むことを確かめる"},"処理":["十二月の基準の日から求める"],"引数":[],"戻り値":[],"副作用":{}}
        self.assertEqual(next_payday("2026-12-28", 1, 5), "2027-01-05")

    def test_不正な入力はValueErrorになる(self):
        # {"責務":{"test_不正な入力はValueErrorになる":"形式・周期・受取日の範囲外を拒否することを確かめる"},"処理":["不正な形式・存在しない日・範囲外の値を渡す"],"引数":[],"戻り値":[],"副作用":{}}
        cases = [
            ("2026/01/25", 1, 25),
            ("2026-02-30", 1, 25),
            ("2026-01-25", 0, 25),
            ("2026-01-25", 1, 29),
            ("2026-01-25", True, 25),
        ]
        for args in cases:
            with self.subTest(args=args):
                with self.assertRaises(ValueError):
                    next_payday(*args)


if __name__ == "__main__":
    unittest.main()
