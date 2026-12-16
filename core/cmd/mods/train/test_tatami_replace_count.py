# 畳の表替えの枚数（U5207）の試験。標準ライブラリの unittest だけを使う。
# {"責務":{"module":"tatami_replace_count の計算結果と拒否する入力を試験する"}}
import unittest

from tatami_replace_count import tatami_replace_count


class TatamiReplaceCountTest(unittest.TestCase):
    # {"責務":{"TatamiReplaceCountTest":"tatami_replace_count の計算結果と拒否する入力を試験する"}}

    # 試験名: 傷んだ畳の数がそのまま枚数になる
    def test_damaged_count_is_returned_as_is(self):
        result = tatami_replace_count(8, 3)
        self.assertEqual(result["枚数"], 3)
        self.assertFalse(result["抑えた"])

    # 試験名: 傷んだ畳の数が部屋の畳の数を超える時は、部屋の数に抑える
    def test_damaged_count_is_capped_by_room(self):
        result = tatami_replace_count(6, 9)
        self.assertEqual(result["枚数"], 6)
        self.assertTrue(result["抑えた"])

    # 試験名: 傷んだ畳が無い時は 0 枚、部屋に畳が無い時も 0 枚
    def test_zero_cases(self):
        self.assertEqual(tatami_replace_count(8, 0)["枚数"], 0)
        self.assertEqual(tatami_replace_count(0, 5)["枚数"], 0)

    # 試験名: 表示の形は「数字 枚」で、単位は枚
    def test_display_uses_sheet_unit(self):
        result = tatami_replace_count(8, 3)
        self.assertEqual(result["表示"], "3 枚")

    # 試験名: 負の値は拒否する
    def test_rejects_negative_values(self):
        with self.assertRaises(ValueError):
            tatami_replace_count(-1, 0)
        with self.assertRaises(ValueError):
            tatami_replace_count(8, -2)

    # 試験名: 整数でない値と真偽値は拒否する
    def test_rejects_non_integer_values(self):
        with self.assertRaises(ValueError):
            tatami_replace_count(8.5, 2)
        with self.assertRaises(ValueError):
            tatami_replace_count(8, True)
        with self.assertRaises(ValueError):
            tatami_replace_count("8", 2)


if __name__ == "__main__":
    unittest.main()
