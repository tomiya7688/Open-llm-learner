#!/usr/bin/env python3
# 曲目の並べ替えと合計時間（U3605）の試験: 季節順、同じ季節の入力順、合計時間の時と分、重複した曲名、不正な入力の拒否。
# {"責務":{"SetlistToolsTest":"曲目の季節順・合計時間・重複の一覧が仕様どおりであり、不正な入力を拒否することを確かめる"},
#  "処理":["季節順と同じ季節の入力順を確かめる","合計時間の時と分の分け方を確かめる","重複した曲名を最初に現れた順で集めることを確かめる","空・季節の誤り・負の分数・型の誤りを拒否することを確かめる"],
#  "引数":[],"戻り値":[],"副作用":{}}
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import setlist_tools  # noqa: E402


class SetlistToolsTest(unittest.TestCase):
    # {"責務":{"test_season_order":"季節順（春・夏・秋・冬）に並ぶことと、同じ季節の中は入力の順を保つことを確かめる"},"処理":["季節の順の並びを確かめる","同じ季節の曲が入力の順のままであることを確かめる"],"引数":[],"戻り値":[],"副作用":{}}
    def test_season_order(self):
        result = setlist_tools.arrange_setlist([
            ("冬の歌", "冬", 4),
            ("夏の歌B", "夏", 3),
            ("春の歌", "春", 5),
            ("夏の歌A", "夏", 2),
            ("秋の歌", "秋", 6),
        ])
        self.assertEqual(
            [s["title"] for s in result["songs"]],
            ["春の歌", "夏の歌B", "夏の歌A", "秋の歌", "冬の歌"],
        )
        self.assertEqual(result["songs"][0], {"title": "春の歌", "season": "春", "minutes": 5})

    # {"責務":{"test_total_time":"合計時間が分の合計であり、時間と分に正しく分かれることを確かめる"},"処理":["60 分未満の合計を確かめる","ちょうど時間になる合計と、時間をまたぐ合計を確かめる","表示文を確かめる"],"引数":[],"戻り値":[],"副作用":{}}
    def test_total_time(self):
        short = setlist_tools.arrange_setlist([("A", "春", 20), ("B", "秋", 15)])
        self.assertEqual((short["total_minutes"], short["hours"], short["rest_minutes"]), (35, 0, 35))
        exact = setlist_tools.arrange_setlist([("A", "春", 30), ("B", "夏", 30)])
        self.assertEqual((exact["hours"], exact["rest_minutes"]), (1, 0))
        over = setlist_tools.arrange_setlist([("A", "春", 60), ("B", "夏", 40), ("C", "冬", 25)])
        self.assertEqual((over["total_minutes"], over["hours"], over["rest_minutes"]), (125, 2, 5))
        self.assertEqual(over["text"], "合計 2時間5分")

    # {"責務":{"test_empty":"曲がない時は、並びが空で合計が 0 になることを確かめる"},"処理":["空の列の結果を確かめる"],"引数":[],"戻り値":[],"副作用":{}}
    def test_empty(self):
        result = setlist_tools.arrange_setlist([])
        self.assertEqual(result["songs"], [])
        self.assertEqual((result["total_minutes"], result["hours"], result["rest_minutes"]), (0, 0, 0))
        self.assertEqual(result["duplicates"], [])

    # {"責務":{"test_duplicates":"同じ曲名が 2 回以上ある曲を、最初に現れた順に一度ずつ集めることを確かめる"},"処理":["重複の一覧と順序を確かめる","重複していない曲が含まれないことを確かめる"],"引数":[],"戻り値":[],"副作用":{}}
    def test_duplicates(self):
        result = setlist_tools.arrange_setlist([
            ("海", "夏", 4),
            ("山", "秋", 3),
            ("海", "冬", 4),
            ("川", "春", 2),
            ("山", "春", 3),
            ("山", "夏", 3),
        ])
        self.assertEqual(result["duplicates"], ["海", "山"])
        self.assertNotIn("川", result["duplicates"])

    # {"責務":{"test_reject_invalid":"不正な入力（空の曲名、季節の誤り、負の分数、型の誤り、形の誤り）を拒否することを確かめる"},"処理":["曲名が空の時の ValueError を確かめる","季節が春夏秋冬でない時の ValueError を確かめる","分数が負の時の ValueError を確かめる","分数が整数でない時の TypeError を確かめる（bool を含む）","3 要素でない時の ValueError を確かめる"],"引数":[],"戻り値":[],"副作用":{}}
    def test_reject_invalid(self):
        with self.assertRaises(ValueError):
            setlist_tools.arrange_setlist([("  ", "春", 3)])
        with self.assertRaises(ValueError):
            setlist_tools.arrange_setlist([("A", "spring", 3)])
        with self.assertRaises(ValueError):
            setlist_tools.arrange_setlist([("A", "春", -1)])
        with self.assertRaises(TypeError):
            setlist_tools.arrange_setlist([("A", "春", 3.5)])
        with self.assertRaises(TypeError):
            setlist_tools.arrange_setlist([("A", "春", True)])
        with self.assertRaises(ValueError):
            setlist_tools.arrange_setlist([("A", "春")])


if __name__ == "__main__":
    unittest.main()
