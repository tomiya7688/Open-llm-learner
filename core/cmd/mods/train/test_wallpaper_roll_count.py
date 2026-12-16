# 壁紙の必要ロール数（U5206）の試験。標準ライブラリの unittest だけを使う。
# {"責務":{"module":"wallpaper_roll_count の計算結果と拒否する入力を試験する"}}
import unittest

from wallpaper_roll_count import wallpaper_roll_count


class WallpaperRollCountTest(unittest.TestCase):
    # {"責務":{"WallpaperRollCountTest":"wallpaper_roll_count の計算結果と拒否する入力を試験する"}}

    # 試験名: 柄の繰り返しが無い時の代表的な計算
    def test_plain_wall_without_pattern(self):
        # 幅 300 cm・高さ 250 cm は、一枚 250 cm が一ロールに 4 枚（1000 / 250）。幅は 6 枚（300 / 53 を切り上げ）なので 2 ロール
        result = wallpaper_roll_count(300, 250, 0)
        self.assertEqual(result["ロール数"], 2)

    # 試験名: 柄の繰り返しで一枚の高さが切り上がり、ロール数が変わる
    def test_pattern_repeat_rounds_strip_height_up(self):
        # 高さ 250 cm を繰り返し 64 cm の倍数にすると 256 cm。一ロールに 3 枚（1000 / 256）なので、6 枚は 2 ロール
        result = wallpaper_roll_count(300, 250, 64)
        self.assertEqual(result["ロール数"], 2)

    # 試験名: 幅が一枚分以内なら一ロールで足りる
    def test_single_strip_needs_one_roll(self):
        result = wallpaper_roll_count(53, 200, 0)
        self.assertEqual(result, {"ロール数": 1, "表示": "1 ロール"})

    # 試験名: 表示の形は「数字 ロール」で、単位はロール
    def test_display_uses_roll_unit(self):
        result = wallpaper_roll_count(300, 250, 0)
        self.assertEqual(result["表示"], "2 ロール")

    # 試験名: 壁の寸法や柄の繰り返しが不正な時は拒否する
    def test_rejects_invalid_dimensions(self):
        with self.assertRaises(ValueError):
            wallpaper_roll_count(0, 250, 0)
        with self.assertRaises(ValueError):
            wallpaper_roll_count(300, -1, 0)
        with self.assertRaises(ValueError):
            wallpaper_roll_count(300, 250, -5)

    # 試験名: 数値でない値、真偽値、無限大は拒否する
    def test_rejects_non_numeric_values(self):
        with self.assertRaises(ValueError):
            wallpaper_roll_count("300", 250, 0)
        with self.assertRaises(ValueError):
            wallpaper_roll_count(True, 250, 0)
        with self.assertRaises(ValueError):
            wallpaper_roll_count(float("inf"), 250, 0)

    # 試験名: 一枚の長さがロールより長い時は拒否する
    def test_rejects_strip_longer_than_roll(self):
        with self.assertRaises(ValueError):
            wallpaper_roll_count(300, 2000, 0)


if __name__ == "__main__":
    unittest.main()
