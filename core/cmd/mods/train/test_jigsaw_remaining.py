# jigsaw_remaining（U5310）の試験。標準ライブラリの unittest だけを使う。
# {"責務":{"module":"ジグソーパズルの残りと完成の割合の計算、拒否する入力、結果の単位と表示を試験する"}}
import unittest

from jigsaw_remaining import jigsaw_remaining


class JigsawRemainingTest(unittest.TestCase):
    # {"責務":{"JigsawRemainingTest":"jigsaw_remaining の残りと割合、拒否する入力、結果の単位と表示を試験する"}}

    # 試験名: 残りは全部から並べた数を引き、割合は小数第一位に四捨五入する
    def test_remaining_and_percent(self):
        result = jigsaw_remaining(1000, 333)
        self.assertEqual(result["remaining"], 667)
        self.assertEqual(result["percent"], 33.3)
        # 3 枚のうち 2 枚 = 66.666… は 66.7
        self.assertEqual(jigsaw_remaining(3, 2)["percent"], 66.7)
        # 16 枚のうち 1 枚 = 6.25 は半数の切り上げ側で 6.3
        self.assertEqual(jigsaw_remaining(16, 1)["percent"], 6.3)
        # 0 枚並べた時は 0.0、全部並べた時は残り 0 と 100.0
        self.assertEqual(jigsaw_remaining(8, 0)["percent"], 0.0)
        full = jigsaw_remaining(8, 8)
        self.assertEqual(full["remaining"], 0)
        self.assertEqual(full["percent"], 100.0)

    # 試験名: 全部が 1 未満、並べた数が範囲外、整数でない入力は ValueError
    def test_rejects_out_of_range_and_non_integer(self):
        with self.assertRaises(ValueError):
            jigsaw_remaining(0, 0)
        with self.assertRaises(ValueError):
            jigsaw_remaining(10, -1)
        with self.assertRaises(ValueError):
            jigsaw_remaining(10, 11)
        with self.assertRaises(ValueError):
            jigsaw_remaining(10.0, 5)
        with self.assertRaises(ValueError):
            jigsaw_remaining(10, True)
        with self.assertRaises(ValueError):
            jigsaw_remaining("10", 5)

    # 試験名: 結果は残りの整数と割合、単位（枚とパーセント）を含む表示の形で返す
    def test_result_form(self):
        result = jigsaw_remaining(1000, 333)
        self.assertIsInstance(result["remaining"], int)
        self.assertIsInstance(result["percent"], float)
        self.assertEqual(result["text"], "残り 667 枚・完成 33.3 パーセント")
        self.assertEqual(jigsaw_remaining(8, 0)["text"], "残り 8 枚・完成 0.0 パーセント")


if __name__ == "__main__":
    unittest.main()
