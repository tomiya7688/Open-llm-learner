# paper_sheet_count（U4716）の試験。標準ライブラリの unittest だけを使う。
# {"責務":{"module":"紙の枚数換算の計算結果と拒否する入力を試験する"}}
import unittest

from paper_sheet_count import paper_sheet_count


class PaperSheetCountTest(unittest.TestCase):
    # {"責務":{"PaperSheetCountTest":"paper_sheet_count の計算結果と拒否する入力を試験する"}}

    # 試験名: 全体の重さを一枚の重さで割り、枚数を切り捨てる
    def test_divides_and_floors_sheet_count(self):
        # 割り切れる場合はそのまま、割り切れない場合は切り捨てる
        self.assertEqual(paper_sheet_count(5.0, 100.0), 20)
        self.assertEqual(paper_sheet_count(5.0, 102.0), 20)
        self.assertEqual(paper_sheet_count(5.0, 109.9), 21)

    # 浮動小数の誤差で整数の商が一つ減らないことを確かめる
    def test_float_error_does_not_drop_a_sheet(self):
        self.assertEqual(paper_sheet_count(0.1, 0.3), 3)

    # 全体が一枚より軽い時は 0 枚
    def test_less_than_one_sheet_is_zero(self):
        self.assertEqual(paper_sheet_count(5.0, 4.9), 0)

    # 数値でない、0 以下、または有限でない値は拒否する
    def test_rejects_invalid_weight(self):
        with self.assertRaises(ValueError):
            paper_sheet_count(0, 100)
        with self.assertRaises(ValueError):
            paper_sheet_count(5, -1)
        with self.assertRaises(ValueError):
            paper_sheet_count("5", 100)
        with self.assertRaises(ValueError):
            paper_sheet_count(True, 100)
        with self.assertRaises(ValueError):
            paper_sheet_count(5, float("inf"))


if __name__ == "__main__":
    unittest.main()
