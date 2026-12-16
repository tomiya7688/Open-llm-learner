# wallpaper_rolls（U4505）の試験。標準ライブラリの unittest だけを使う。
# {"責務":{"module":"壁の寸法と壁紙のロールから必要なロール数を求める関数の計算結果と拒否する入力を試験する"}}
import unittest

from wallpaper_rolls import wallpaper_count


class WallpaperCountTest(unittest.TestCase):
    # {"責務":{"WallpaperCountTest":"wallpaper_count の計算結果と拒否する入力を試験する"}}

    # 試験名: 柄合わせの分を足し、ロール数を切り上げる
    def test_pattern_allowance_and_round_up(self):
        # 壁の幅 300 cm、ロールの幅 53 cm なら 6 本。高さ 240 cm と柄 30 cm で一本 270 cm。
        # ロール長 1000 cm なら一ロールから 3 本取れ、6 本は 2 ロールになる
        self.assertEqual(wallpaper_count(300, 240, 53, 1000, 30), 2)
        # 壁の幅 371 cm なら 7 本。3 本ずつなので 3 ロールに切り上げる
        self.assertEqual(wallpaper_count(371, 240, 53, 1000, 30), 3)

    # 柄の繰り返しが 0 なら柄合わせの分を足さない
    def test_zero_repeat_adds_nothing(self):
        # 高さ 240 cm で一本 240 cm、ロール長 1000 cm なら 4 本取れる。6 本は 2 ロール
        self.assertEqual(wallpaper_count(300, 240, 53, 1000, 0), 2)

    # 一本の長さがロールに入らない時は拒否する
    def test_rejects_strip_longer_than_roll(self):
        with self.assertRaises(ValueError):
            wallpaper_count(300, 240, 53, 200, 30)

    # 寸法が 0 以下や数値でない時は拒否する
    def test_rejects_bad_length(self):
        with self.assertRaises(ValueError):
            wallpaper_count(0, 240, 53, 1000, 30)
        with self.assertRaises(ValueError):
            wallpaper_count(300, 240, 53, 1000, -1)
        with self.assertRaises(ValueError):
            wallpaper_count(300, "240", 53, 1000, 30)
