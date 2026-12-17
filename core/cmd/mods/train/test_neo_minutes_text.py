# neo_minutes_text の試験。正常な分数・境界の分数・拒否される値を確かめる。標準ライブラリ unittest のみ。ネットワークは使わない。

import unittest

from neo_minutes_text import minutes_text


# {"責務":{"MinutesTextTest":"minutes_text の日本語の文字列、境界、不正な型と値の拒否を確かめる"},
#  "処理":["時間と分の両方がある値を確かめる","時間が 0 の値と 0 分の値を確かめる","負の値・bool・型違いを拒否するか確かめる"]}
class MinutesTextTest(unittest.TestCase):
    # 正常: 時間と分がある時は「2時間5分」
    def test_hours_and_minutes(self):
        self.assertEqual(minutes_text(125), "2時間5分")

    # 正常: 時間が 0 の時は「5分」（時の部分を省く）
    def test_minutes_only(self):
        self.assertEqual(minutes_text(5), "5分")

    # 正常: 0 分は「0分」
    def test_zero(self):
        self.assertEqual(minutes_text(0), "0分")

    # 正常: ちょうど 1 時間は分の部分を 0 で出す
    def test_exact_hour(self):
        self.assertEqual(minutes_text(120), "2時間0分")

    # 拒否: 負の値は ValueError
    def test_negative_rejected(self):
        with self.assertRaises(ValueError):
            minutes_text(-1)

    # 拒否: bool は TypeError
    def test_bool_rejected(self):
        with self.assertRaises(TypeError):
            minutes_text(True)

    # 拒否: float と文字列は TypeError
    def test_non_int_rejected(self):
        with self.assertRaises(TypeError):
            minutes_text(1.5)
        with self.assertRaises(TypeError):
            minutes_text("5")


if __name__ == "__main__":
    unittest.main()
