# floor_tile_count（U5522）の試験。標準ライブラリの unittest だけを使う。
# {"責務":{"module":"床の縦横とタイルの縦横から枚数を求める関数の計算結果、拒否する入力、結果の型と表示を試験する"}}
import unittest

from floor_tile_count import floor_tile_count


class FloorTileCountTest(unittest.TestCase):
    # {"責務":{"FloorTileCountTest":"floor_tile_count の計算結果、拒否する入力、結果の型と表示を試験する"}}

    # 試験名: 代表的な値で 床の面積 × 1.1 ÷ タイル一枚の面積を切り上げた枚数になる
    def test_representative_values(self):
        # 3 m × 4 m = 12 m²、× 1.1 = 13.2 m²、30 cm 角（0.09 m²）で 146.67 → 147 枚
        self.assertEqual(floor_tile_count(3, 4, 30, 30)["値"], 147)
        # 2 m × 2 m = 4 m²、× 1.1 = 4.4 m²、50 cm 角（0.25 m²）で 17.6 → 18 枚
        self.assertEqual(floor_tile_count(2, 2, 50, 50)["値"], 18)
        # 1 m × 1 m = 1 m²、× 1.1 = 1.1 m²、10 cm 角（0.01 m²）で、ちょうど 110 枚（切り上げても 110）
        self.assertEqual(floor_tile_count(1, 1, 10, 10)["値"], 110)
        # 1 m × 1 m、100 cm 角で 1.1 → 2 枚
        self.assertEqual(floor_tile_count(1, 1, 100, 100)["値"], 2)

    # 試験名: 負の値や範囲外の入力は ValueError にする
    def test_rejects_negative_and_out_of_range(self):
        with self.assertRaises(ValueError):
            floor_tile_count(-3, 4, 30, 30)
        with self.assertRaises(ValueError):
            floor_tile_count(0.4, 4, 30, 30)
        with self.assertRaises(ValueError):
            floor_tile_count(3, 31, 30, 30)
        with self.assertRaises(ValueError):
            floor_tile_count(3, 4, 4, 30)
        with self.assertRaises(ValueError):
            floor_tile_count(3, 4, 30, 121)
        # 数値でない入力（文字列と bool）も拒否する
        with self.assertRaises(ValueError):
            floor_tile_count("3", 4, 30, 30)
        with self.assertRaises(ValueError):
            floor_tile_count(True, 4, 30, 30)

    # 試験名: 結果の単位と表示の形を確かめる
    def test_unit_and_display(self):
        result = floor_tile_count(3, 4, 30, 30)
        # 結果は辞書で、値は int、単位は枚
        self.assertIsInstance(result, dict)
        self.assertIsInstance(result["値"], int)
        self.assertEqual(result["単位"], "枚")
        # 表示は枚数と単位の文字列
        self.assertEqual(result["表示"], "147 枚")


if __name__ == "__main__":
    unittest.main()
