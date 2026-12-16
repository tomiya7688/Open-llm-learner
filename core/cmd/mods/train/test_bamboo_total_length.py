# bamboo_total_length（U4805）の試験。標準ライブラリの unittest だけを使う。
# {"責務":{"module":"竹の長さの合計、丸め、拒否する入力を試験する"}}
import unittest

from bamboo_total_length import bamboo_total_length


class BambooTotalLengthTest(unittest.TestCase):
    # {"責務":{"BambooTotalLengthTest":"bamboo_total_length の合計と拒否する入力を試験する"}}

    # 試験名: 一覧の合計を小数第二位に丸める
    def test_sum_is_rounded_to_two_decimals(self):
        # 1.234 + 2.345 + 0.001 = 3.58 になる（小数第三位以下は丸める）
        self.assertEqual(bamboo_total_length([1.234, 2.345, 0.001]), 3.58)
        # 整数だけの一覧も、合計を小数の値として返す
        self.assertEqual(bamboo_total_length([1, 2, 3]), 6.0)

    # 試験名: 空の一覧は 0.0 を返す
    def test_empty_list_returns_zero(self):
        self.assertEqual(bamboo_total_length([]), 0.0)

    # 試験名: 負の長さは拒否する
    def test_rejects_negative_length(self):
        # 一本でも負の長さがあれば拒否する
        with self.assertRaises(ValueError):
            bamboo_total_length([1.5, -0.2])

    # 試験名: 一覧の型や要素の型が不正な時は拒否する
    def test_rejects_wrong_type(self):
        # 一覧でなく単独の数値は拒否する
        with self.assertRaises(ValueError):
            bamboo_total_length(3.0)
        # 文字列の要素は拒否する
        with self.assertRaises(ValueError):
            bamboo_total_length([1.0, "2.0"])
        # 無限大は拒否する
        with self.assertRaises(ValueError):
            bamboo_total_length([float("inf")])


if __name__ == "__main__":
    unittest.main()
