# hive_frame_count（U4821）の試験。標準ライブラリの unittest だけを使う。
# {"責務":{"module":"巣枠の総数の計算と不正な入力の拒否を試験する"}}
import unittest

from hive_frame_count import hive_frame_count


class HiveFrameCountTest(unittest.TestCase):
    # {"責務":{"HiveFrameCountTest":"hive_frame_count の計算結果と拒否する入力を試験する"}}

    # 段数に一段の枠数を掛けて総数を返す
    def test_multiplies_stories_by_frames(self):
        self.assertEqual(hive_frame_count(3, 10), 30)
        self.assertEqual(hive_frame_count(1, 1), 1)

    # 段数が 0 以下なら拒否する
    def test_rejects_zero_or_negative_stories(self):
        with self.assertRaises(ValueError):
            hive_frame_count(0, 10)
        with self.assertRaises(ValueError):
            hive_frame_count(-1, 10)

    # 枠数が 0 以下なら拒否する
    def test_rejects_zero_or_negative_frames(self):
        with self.assertRaises(ValueError):
            hive_frame_count(2, 0)
        with self.assertRaises(ValueError):
            hive_frame_count(2, -5)

    # 整数でない値（小数・真偽値）は拒否する
    def test_rejects_non_integer_values(self):
        with self.assertRaises(ValueError):
            hive_frame_count(2.5, 10)
        with self.assertRaises(ValueError):
            hive_frame_count(2, True)


if __name__ == "__main__":
    unittest.main()
