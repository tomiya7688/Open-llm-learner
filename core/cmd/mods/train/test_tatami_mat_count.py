# tatami_mat_count（U5408）の試験。標準ライブラリの unittest だけを使う。
# {"責務":{"module":"畳の枚数の計算、範囲外の拒否、結果の型と表示を試験する"}}
import unittest

from tatami_mat_count import tatami_mat_count


class TatamiMatCountTest(unittest.TestCase):
    # {"責務":{"TatamiMatCountTest":"tatami_mat_count の計算結果と拒否する入力を試験する"}}

    # 試験名: 代表的な値で切り上げの枚数が求まる
    def test_representative_values(self):
        self.assertEqual(tatami_mat_count(180, 90)["値"], 1)   # ちょうど一枚
        self.assertEqual(tatami_mat_count(180, 91)["値"], 2)   # わずかに超えると切り上げ
        self.assertEqual(tatami_mat_count(360, 180)["値"], 4)  # 四畳半の二倍
        self.assertEqual(tatami_mat_count(2000, 2000)["値"], 247)  # 4000000 ÷ 16200 を切り上げ

    # 試験名: 負の値や範囲外の入力は ValueError
    def test_rejects_negative_and_out_of_range(self):
        with self.assertRaises(ValueError):
            tatami_mat_count(-180, 90)
        with self.assertRaises(ValueError):
            tatami_mat_count(49, 90)
        with self.assertRaises(ValueError):
            tatami_mat_count(180, 2001)
        with self.assertRaises(ValueError):
            tatami_mat_count(180.0, 90)
        with self.assertRaises(ValueError):
            tatami_mat_count(True, 90)

    # 試験名: 結果の型と表示の形（枚）を確かめる
    def test_result_type_and_display(self):
        result = tatami_mat_count(360, 180)
        self.assertIsInstance(result["値"], int)
        self.assertEqual(result["表示"], "4 枚")
        self.assertEqual(tatami_mat_count(180, 91)["表示"], "2 枚")


if __name__ == "__main__":
    unittest.main()
