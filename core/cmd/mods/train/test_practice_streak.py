#!/usr/bin/env python3
# 練習の連続日数（U4211）の試験。途切れた日の後の数え直し、今日の練習が無い場合、入力の拒否を確かめる。
# {"責務":{"PracticeStreakTest":"連続日数の数え方と入力の検査を確かめる"},
#  "処理":["連続が途切れた後に数え直すことを見る","今日の練習が無ければ 0 を返すことを見る","不正な入力を ValueError で拒否することを見る"],
#  "引数":[],"戻り値":[],"副作用":{"ファイル":"なし","ネットワーク":"なし"}}
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import practice_streak  # noqa: E402


class PracticeStreakTest(unittest.TestCase):
    # {"責務":{"PracticeStreakTest":"連続日数の試験をまとめる"},"処理":[],"引数":[],"戻り値":[]}

    # {"責務":{"test_途切れた日の後は数え直す":"途切れた日より前の連続を捨てて、今日までを数え直すことを確かめる"},
    #  "処理":["途中で一日抜けた一覧を渡す","今日までの連続だけが数えられることを見る"],
    #  "引数":[],"戻り値":[]}
    def test_途切れた日の後は数え直す(self):
        dates = ["2026-12-10", "2026-12-11", "2026-12-13", "2026-12-14", "2026-12-15", "2026-12-16"]
        self.assertEqual(practice_streak.practice_streak(dates, "2026-12-16"), 4)
        self.assertEqual(practice_streak.practice_streak(["2026-12-01", "2026-12-02", "2026-12-04"], "2026-12-04"), 1)

    # {"責務":{"test_今日の練習が無ければ0":"今日の練習が無い場合に 0 を返すことを確かめる"},
    #  "処理":["昨日までの練習だけを渡す","0 が返ることを見る"],"引数":[],"戻り値":[]}
    def test_今日の練習が無ければ0(self):
        self.assertEqual(practice_streak.practice_streak(["2026-12-14", "2026-12-15"], "2026-12-16"), 0)
        self.assertEqual(practice_streak.practice_streak([], "2026-12-16"), 0)

    # {"責務":{"test_重複と閏年を正しく数える":"同じ日の重複を一日と数え、閏年の日付をまたいで数えることを確かめる"},
    #  "処理":["重複を含む一覧を渡す","2028年2月29日をまたぐ連続を渡す"],"引数":[],"戻り値":[]}
    def test_重複と閏年を正しく数える(self):
        dates = ["2028-02-28", "2028-02-28", "2028-02-29", "2028-03-01"]
        self.assertEqual(practice_streak.practice_streak(dates, "2028-03-01"), 3)

    # {"責務":{"test_不正な入力を拒否する":"形式違い・存在しない日付・未来の日付・一覧でない値を ValueError にすることを確かめる"},
    #  "処理":["各の不正な入力を渡す","ValueError が出ることを見る"],"引数":[],"戻り値":[]}
    def test_不正な入力を拒否する(self):
        with self.assertRaises(ValueError):
            practice_streak.practice_streak(["2026/12/16"], "2026-12-16")
        with self.assertRaises(ValueError):
            practice_streak.practice_streak(["2026-02-30"], "2026-12-16")
        with self.assertRaises(ValueError):
            practice_streak.practice_streak(["2026-12-17"], "2026-12-16")
        with self.assertRaises(ValueError):
            practice_streak.practice_streak("2026-12-16", "2026-12-16")
        with self.assertRaises(ValueError):
            practice_streak.practice_streak(["2026-12-16"], None)


if __name__ == "__main__":
    unittest.main()
