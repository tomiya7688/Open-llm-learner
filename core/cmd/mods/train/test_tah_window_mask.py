# tah_window_mask の試験。標準ライブラリの unittest だけを使う。
# {"責務":{"module":"窓付き因果マスクの形と真偽、入力の検査を試験する"}}
import unittest

from tah_window_mask import causal_window_mask


class CausalWindowMaskTest(unittest.TestCase):
    # {"責務":{"CausalWindowMaskTest":"causal_window_mask の正常・境界・不正の入力を試験する"}}

    # 試験名: 窓 3 の時、各行は直近 3 つだけが True になる
    def test_window_three_rows(self):
        mask = causal_window_mask(5, 3)
        self.assertEqual(mask[0], [True, False, False, False, False])
        self.assertEqual(mask[2], [True, True, True, False, False])
        self.assertEqual(mask[4], [False, False, True, True, True])

    # 試験名: 窓が長さ以上なら通常の因果マスク（下三角）になる（境界）
    def test_large_window_is_plain_causal(self):
        mask = causal_window_mask(4, 10)
        for t in range(4):
            for j in range(4):
                self.assertEqual(mask[t][j], j <= t)

    # 試験名: 窓 1 は対角だけが True になり、長さ 1 の行列も作れる（境界）
    def test_window_one_is_diagonal(self):
        mask = causal_window_mask(3, 1)
        self.assertEqual(mask, [[True, False, False], [False, True, False], [False, False, True]])
        self.assertEqual(causal_window_mask(1, 1), [[True]])

    # 試験名: 行列は length × length の正方形で、未来の位置は必ず False
    def test_square_and_no_future(self):
        mask = causal_window_mask(6, 2)
        self.assertEqual(len(mask), 6)
        for row in mask:
            self.assertEqual(len(row), 6)
        self.assertFalse(any(mask[1][2:]))

    # 試験名: 1 未満の値は ValueError
    def test_non_positive_rejected(self):
        with self.assertRaises(ValueError):
            causal_window_mask(0, 3)
        with self.assertRaises(ValueError):
            causal_window_mask(3, 0)

    # 試験名: 整数でない値（bool を含む）は TypeError
    def test_non_int_rejected(self):
        with self.assertRaises(TypeError):
            causal_window_mask(3.0, 2)
        with self.assertRaises(TypeError):
            causal_window_mask(3, True)
        with self.assertRaises(TypeError):
            causal_window_mask("3", 2)


if __name__ == "__main__":
    unittest.main()
