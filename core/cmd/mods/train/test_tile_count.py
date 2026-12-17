# tile_count（U5306）の試験。標準ライブラリの unittest だけを使う。
# {"責務":{"module":"タイルの枚数の計算、拒否する入力、結果の単位と表示を試験する"}}
import unittest

from tile_count import tile_count


class TileCountTest(unittest.TestCase):
    # {"責務":{"TileCountTest":"tile_count の計算結果、拒否する入力、結果の単位と表示を試験する"}}

    # 試験名: 縦と横を切り上げて求め、1.1 倍して切り上げる
    def test_counts_with_ten_percent_margin(self):
        # 300 × 200 cm、一辺 30 cm: 縦 10、横 ceil(200/30)=7、70 × 1.1 = 77
        self.assertEqual(tile_count(300, 200, 30)["count"], 77)
        # 100 × 100 cm、一辺 30 cm: 縦横とも 4、16 × 1.1 = 17.6 を切り上げて 18
        self.assertEqual(tile_count(100, 100, 30)["count"], 18)
        # 割り切れて 1.1 倍が整数になる場合も、浮動小数点の誤差で増えない（100 × 1.1 = 110）
        self.assertEqual(tile_count(100, 100, 10)["count"], 110)

    # 試験名: 0 以下、一辺の範囲外、数値でない入力は ValueError
    def test_rejects_negative_and_out_of_range(self):
        with self.assertRaises(ValueError):
            tile_count(-100, 200, 30)
        with self.assertRaises(ValueError):
            tile_count(300, 0, 30)
        with self.assertRaises(ValueError):
            tile_count(300, 200, 0)
        with self.assertRaises(ValueError):
            tile_count(300, 200, 121)
        with self.assertRaises(ValueError):
            tile_count(300, 200, True)
        with self.assertRaises(ValueError):
            tile_count(float("nan"), 200, 30)
        with self.assertRaises(ValueError):
            tile_count("300", 200, 30)

    # 試験名: 一辺の範囲の両端は受け付け、結果は単位（枚）の整数と表示の形で返す
    def test_boundary_and_result_form(self):
        # 一辺 120 cm の 1 枚は、1 × 1 × 1.1 を切り上げて 2 枚
        result = tile_count(120, 120, 120)
        self.assertEqual(result["count"], 2)
        self.assertIsInstance(result["count"], int)
        self.assertEqual(result["unit"], "枚")
        self.assertEqual(result["text"], "2 枚")
        # 一辺 1 cm の境界も受け付ける（1 × 1 のとき 1.1 を切り上げて 2 枚）
        self.assertEqual(tile_count(1, 1, 1)["count"], 2)
        # 表示は枚数と単位を空白で区切った形
        self.assertEqual(tile_count(300, 200, 30)["text"], "77 枚")


if __name__ == "__main__":
    unittest.main()
