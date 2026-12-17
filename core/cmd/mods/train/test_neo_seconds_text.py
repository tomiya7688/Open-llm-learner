# neo_seconds_text の試験。正常な秒数・0 の部分の省略・拒否される値を確かめる。標準ライブラリ unittest のみ。ネットワークは使わない。

import unittest

from neo_seconds_text import seconds_text


# {"責務":{"SecondsTextTest":"seconds_text の日本語の文字列、0 の部分の省略、不正な型と値の拒否を確かめる"},
#  "処理":["時・分・秒がある値を確かめる","時と分が 0 の部分の省略を確かめる","0 秒と境界の値を確かめる","負の値・bool・型違いを拒否するか確かめる"]}
class SecondsTextTest(unittest.TestCase):
    # 正常: 時・分・秒がある時は「1時間2分3秒」
    def test_hours_minutes_seconds(self):
        self.assertEqual(seconds_text(3723), "1時間2分3秒")

    # 正常: 時が 0 の時は時の部分を省く（「1分5秒」）
    def test_no_hours(self):
        self.assertEqual(seconds_text(65), "1分5秒")

    # 正常: 時と分が 0 の時は秒だけを出す（「45秒」）
    def test_seconds_only(self):
        self.assertEqual(seconds_text(45), "45秒")

    # 正常: 0 秒は「0秒」
    def test_zero(self):
        self.assertEqual(seconds_text(0), "0秒")

    # 正常: ちょうど 1 時間は分の部分を省き、秒は 0 でも出す
    def test_exact_hour(self):
        self.assertEqual(seconds_text(3600), "1時間0秒")

    # 拒否: 負の値は ValueError
    def test_negative_rejected(self):
        with self.assertRaises(ValueError):
            seconds_text(-1)

    # 拒否: bool は TypeError
    def test_bool_rejected(self):
        with self.assertRaises(TypeError):
            seconds_text(False)

    # 拒否: float と文字列は TypeError
    def test_non_int_rejected(self):
        with self.assertRaises(TypeError):
            seconds_text(2.0)
        with self.assertRaises(TypeError):
            seconds_text("60")


if __name__ == "__main__":
    unittest.main()
