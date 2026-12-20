# split_token_windows の試験（設計書 R21）。正常系・境界・TypeError・ValueError を確かめる。
# 外部への通信・保存は行わない。
# 判断: 標準の unittest のみを使い、他モジュールへの依存を置かない。

import unittest

from token_window_split import split_token_windows


# {"責務":{"TestSplitTokenWindows":"split_token_windows の正常系・境界・エラーを確かめる"},
#  "処理":["空の入力・重なりあり・重なりなし・窓と同じ長さ・窓より短い入力を確かめる","型と範囲の誤りを確かめる"],
#  "補足":"各試験は独立していて、順序に依存しない。"}
class TestSplitTokenWindows(unittest.TestCase):

    # 空の入力は空の list を返す
    def test_empty_input_returns_empty_list(self):
        self.assertEqual(split_token_windows([], 3, 2), [])

    # 重なりのある窓に分け、最後の窓は残り全部になる
    def test_overlapping_windows_with_remainder(self):
        # 5 件、窓 3、刻み 2: [0,1,2] と [2,3,4] で末尾に届く
        self.assertEqual(split_token_windows([0, 1, 2, 3, 4], 3, 2), [[0, 1, 2], [2, 3, 4]])

    # 末尾に届かない時は、最後の窓が残りの全部になる
    def test_last_window_holds_remainder(self):
        # 4 件、窓 3、刻み 2: [0,1,2] の次は [2,3] が残り全部
        self.assertEqual(split_token_windows([10, 11, 12, 13], 3, 2), [[10, 11, 12], [12, 13]])

    # 刻みと窓が同じなら、重なりのない分割になる
    def test_stride_equal_window_no_overlap(self):
        self.assertEqual(split_token_windows([1, 2, 3, 4, 5, 6], 2, 2), [[1, 2], [3, 4], [5, 6]])

    # 入力の長さが窓と同じなら、窓は 1 つだけになる（境界）
    def test_input_equal_to_window_gives_single_window(self):
        self.assertEqual(split_token_windows([7, 8, 9], 3, 1), [[7, 8, 9]])

    # 入力が窓より短い時は、全体を 1 つの窓にする（境界）
    def test_input_shorter_than_window_gives_single_window(self):
        self.assertEqual(split_token_windows([7, 8], 5, 3), [[7, 8]])

    # 窓が 1 で刻みも 1 なら、要素ごとに 1 件の窓になる（境界）
    def test_window_one_stride_one(self):
        self.assertEqual(split_token_windows([4, 5, 6], 1, 1), [[4], [5], [6]])

    # 戻り値の窓は入力と別の list であり、入力を変更しない
    def test_returns_new_lists_and_does_not_mutate_input(self):
        tokens = [1, 2, 3, 4]
        result = split_token_windows(tokens, 2, 2)
        self.assertEqual(tokens, [1, 2, 3, 4])
        result[0].append(99)
        self.assertEqual(tokens, [1, 2, 3, 4])

    # 入力が list でなければ TypeError
    def test_non_list_input_raises_type_error(self):
        with self.assertRaises(TypeError):
            split_token_windows((1, 2, 3), 2, 1)

    # 要素が整数でなければ（bool を含む）TypeError
    def test_non_int_element_raises_type_error(self):
        with self.assertRaises(TypeError):
            split_token_windows([1, "2", 3], 2, 1)
        with self.assertRaises(TypeError):
            split_token_windows([1, True, 3], 2, 1)

    # window や stride が整数でなければ TypeError
    def test_non_int_window_or_stride_raises_type_error(self):
        with self.assertRaises(TypeError):
            split_token_windows([1, 2, 3], 2.0, 1)
        with self.assertRaises(TypeError):
            split_token_windows([1, 2, 3], 2, "1")

    # stride が window より大きければ ValueError
    def test_stride_greater_than_window_raises_value_error(self):
        with self.assertRaises(ValueError):
            split_token_windows([1, 2, 3, 4], 2, 3)

    # window や stride が 0 以下なら ValueError（境界の 0 を含む）
    def test_non_positive_window_or_stride_raises_value_error(self):
        with self.assertRaises(ValueError):
            split_token_windows([1, 2, 3], 0, 1)
        with self.assertRaises(ValueError):
            split_token_windows([1, 2, 3], 2, 0)
        with self.assertRaises(ValueError):
            split_token_windows([1, 2, 3], -1, 1)


if __name__ == "__main__":
    unittest.main()
