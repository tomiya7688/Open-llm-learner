# shogi_seconds_per_move（U5417）の試験。標準ライブラリの unittest だけを使う。
# {"責務":{"module":"将棋の一手の持ち時間の計算、四捨五入、拒否する入力、結果の型と表示を試験する"}}
import unittest

from shogi_seconds_per_move import shogi_seconds_per_move


class ShogiSecondsPerMoveTest(unittest.TestCase):
    # {"責務":{"ShogiSecondsPerMoveTest":"shogi_seconds_per_move の計算結果・四捨五入・拒否する入力・表示を試験する"}}

    # 試験名: 代表的な値で一手あたりの秒数を求める
    def test_representative_values(self):
        # 60 分を 100 手で指すと 36 秒
        self.assertEqual(shogi_seconds_per_move(60, 100), 36)
        # 10 分を 7 手で割ると 85.7 秒で、四捨五入すると 86 秒
        self.assertEqual(shogi_seconds_per_move(10, 7), 86)

    # 試験名: 半分の値は切り上げる
    def test_rounds_half_up(self):
        # 1 分 = 60 秒を 8 手で割ると 7.5 秒で、切り上げて 8 秒
        self.assertEqual(shogi_seconds_per_move(1, 8), 8)

    # 試験名: 上限の入力は範囲内として計算する
    def test_maximum_input(self):
        # 600 分を 300 手で割ると 120 秒
        self.assertEqual(shogi_seconds_per_move(600, 300), 120)

    # 試験名: 持ち時間・手数が範囲外、または負の値なら ValueError
    def test_rejects_out_of_range_and_negative(self):
        with self.assertRaises(ValueError):
            shogi_seconds_per_move(0, 100)
        with self.assertRaises(ValueError):
            shogi_seconds_per_move(601, 100)
        with self.assertRaises(ValueError):
            shogi_seconds_per_move(60, 0)
        with self.assertRaises(ValueError):
            shogi_seconds_per_move(60, 301)
        with self.assertRaises(ValueError):
            shogi_seconds_per_move(-60, 100)

    # 試験名: 整数でない値・bool は ValueError
    def test_rejects_non_integer(self):
        with self.assertRaises(ValueError):
            shogi_seconds_per_move(60, 2.5)
        with self.assertRaises(ValueError):
            shogi_seconds_per_move(True, 100)
        with self.assertRaises(ValueError):
            shogi_seconds_per_move("60", 100)

    # 試験名: 結果は整数で、単位（秒）を付けて表示できる
    def test_result_type_and_display(self):
        result = shogi_seconds_per_move(10, 7)
        self.assertIsInstance(result, int)
        self.assertEqual(f"{result} 秒", "86 秒")


if __name__ == "__main__":
    unittest.main()
