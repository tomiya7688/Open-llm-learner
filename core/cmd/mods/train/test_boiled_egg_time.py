# boiled_egg_time（U5301）の試験。標準ライブラリの unittest だけを使う。
# {"責務":{"module":"ゆで卵の茹で時間の式、範囲外・未知の好みの拒否、結果の型と表示を試験する"}}
import unittest

from boiled_egg_time import boiled_egg_time


class BoiledEggTimeTest(unittest.TestCase):
    # {"責務":{"BoiledEggTimeTest":"boiled_egg_time の代表値、拒否する入力、結果の型を試験する"}}

    # 試験名: 基準の茹で時間と、60 グラムを超えた段数の加算を代表値で確かめる
    def test_typical_values(self):
        # 60 グラムの半熟は基準の 6 分、30 グラムの固ゆでは基準の 10 分
        self.assertEqual(boiled_egg_time(60, "半熟"), 6)
        self.assertEqual(boiled_egg_time(30, "固ゆで"), 10)
        # 65 グラムはまだ 1 段に達しないので、固ゆでは 10 分のまま
        self.assertEqual(boiled_egg_time(65, "固ゆで"), 10)
        # 100 グラムの固ゆでは 4 段で +2 分、12 分になる
        self.assertEqual(boiled_egg_time(100, "固ゆで"), 12)
        # 120 グラムの半熟は 6 段で +3 分、9 分になる
        self.assertEqual(boiled_egg_time(120, "半熟"), 9)

    # 試験名: 0.5 分の端数は四捨五入（切り上げ）される
    def test_half_minute_rounds_up(self):
        # 70 グラムの半熟は 6.5 分になり、7 分に切り上げる
        self.assertEqual(boiled_egg_time(70, "半熟"), 7)

    # 試験名: 負の値、範囲外の重さ、未知の好みは ValueError
    def test_rejects_out_of_range_and_unknown(self):
        with self.assertRaises(ValueError):
            boiled_egg_time(-5, "半熟")
        with self.assertRaises(ValueError):
            boiled_egg_time(29, "半熟")
        with self.assertRaises(ValueError):
            boiled_egg_time(121, "固ゆで")
        with self.assertRaises(ValueError):
            boiled_egg_time(60, "生")
        with self.assertRaises(ValueError):
            boiled_egg_time(True, "半熟")

    # 試験名: 結果は整数の分で、表示の形は「9分」になる
    def test_result_is_int_minutes(self):
        result = boiled_egg_time(120, "半熟")
        self.assertIsInstance(result, int)
        self.assertNotIsInstance(result, bool)
        self.assertEqual(f"{result}分", "9分")


if __name__ == "__main__":
    unittest.main()
