# spaced_review（U3102）の単体試験。標準ライブラリの unittest だけを使う。
# {"責務":{"SpacedReviewTest":"next_review の段階ごとの結果と、入力の拒否を確かめる"},
#  "処理":["誤答の戻り値を確かめる","連続 1・2・3 以上の間隔を確かめる","不正な入力の拒否を確かめる"],
#  "引数":{},"戻り値":{},"副作用":{"ファイル":"なし"}}

import math
import unittest

from spaced_review import next_review


# {"責務":{"SpacedReviewTest":"next_review の振る舞いを検査する"},
#  "処理":["誤答・連続段階・切り上げ・拒否の各テストを実行する"],
#  "引数":{},"戻り値":{},"副作用":{"ファイル":"なし"}}
class SpacedReviewTest(unittest.TestCase):

    # 誤答なら間隔は 1 日、連続数は 0 になることを確かめる
    def test_wrong_answer_resets(self):
        self.assertEqual(next_review(10, False, 4), {"interval_days": 1, "streak": 0})
        self.assertEqual(next_review(0, False, 0), {"interval_days": 1, "streak": 0})

    # 初回の正答（連続 1 になる）は 1 日になることを確かめる
    def test_first_correct_gives_one_day(self):
        self.assertEqual(next_review(0, True, 0), {"interval_days": 1, "streak": 1})

    # 連続 2 になる正答は 3 日になることを確かめる
    def test_second_correct_gives_three_days(self):
        self.assertEqual(next_review(1, True, 1), {"interval_days": 3, "streak": 2})

    # 連続 3 以上の正答は直前の間隔の 2.5 倍を切り上げることを確かめる
    def test_later_correct_multiplies_and_rounds_up(self):
        self.assertEqual(next_review(3, True, 2), {"interval_days": 8, "streak": 3})
        self.assertEqual(next_review(4, True, 3), {"interval_days": 10, "streak": 4})
        self.assertEqual(next_review(5, True, 4), {"interval_days": 13, "streak": 5})
        self.assertEqual(next_review(1, True, 5), {"interval_days": 3, "streak": 6})

    # 整数の式が ceil(間隔 * 2.5) と同じ値になることを、多くの値で確かめる
    def test_integer_formula_matches_ceil(self):
        for prev in range(1, 500):
            got = next_review(prev, True, 3)["interval_days"]
            self.assertEqual(got, max(1, math.ceil(prev * 2.5)), prev)

    # 連続 3 以上で直前の間隔が 0 の時も最低 1 日になることを確かめる
    def test_minimum_one_day(self):
        self.assertEqual(next_review(0, True, 2), {"interval_days": 1, "streak": 3})

    # 大きな間隔でも浮動小数の誤差が出ないことを確かめる
    def test_large_interval_is_exact(self):
        big = 10**30 + 1
        self.assertEqual(next_review(big, True, 3)["interval_days"], (big * 5 + 1) // 2)

    # prev_interval の不正（bool・負・非整数）は ValueError になることを確かめる
    def test_rejects_bad_prev_interval(self):
        for bad in (True, False, -1, 1.0, "1", None):
            with self.assertRaises(ValueError, msg=repr(bad)):
                next_review(bad, True, 0)

    # correct が真偽値でなければ ValueError になることを確かめる
    def test_rejects_bad_correct(self):
        for bad in (1, 0, None, "True"):
            with self.assertRaises(ValueError, msg=repr(bad)):
                next_review(1, bad, 0)

    # streak の不正（bool・負・非整数）は ValueError になることを確かめる
    def test_rejects_bad_streak(self):
        for bad in (True, -1, 1.0, "0", None):
            with self.assertRaises(ValueError, msg=repr(bad)):
                next_review(1, True, bad)


    # 連続正答数が大きくても、間隔と連続数が整数のまま正しく増えることを確かめる
    def test_large_streak(self):
        self.assertEqual(next_review(10, True, 10**6), {"interval_days": 25, "streak": 1000001})

    # 直前の間隔が 1 や 2 のときの切り上げ（2.5 倍の結果が整数になる境界）を確かめる
    def test_small_prev_interval_rounds_up(self):
        self.assertEqual(next_review(1, True, 2), {"interval_days": 3, "streak": 3})
        self.assertEqual(next_review(2, True, 2), {"interval_days": 5, "streak": 3})

    # 誤答なら、連続数が 0 でも大きくても、連続数は 0 と間隔 1 日に戻ることを確かめる
    def test_wrong_answer_resets_streak_to_zero(self):
        self.assertEqual(next_review(7, False, 0), {"interval_days": 1, "streak": 0})
        self.assertEqual(next_review(1, False, 100), {"interval_days": 1, "streak": 0})


if __name__ == "__main__":
    unittest.main()
