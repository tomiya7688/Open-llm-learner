# neo_split_counts の試験。正常系と拒否系を unittest で確かめる。
import unittest

from neo_split_counts import split_counts


class SplitCountsTest(unittest.TestCase):
    # 正常系: 四捨五入（半分は切り上げ）と、検証が残りになること

    def test_splits_by_ratio(self):
        # 100 件の 0.8 は学習 80・検証 20
        self.assertEqual(split_counts(100, 0.8), (80, 20))

    def test_half_rounds_up(self):
        # 5 件の 0.5 は 2.5 → 3 件（半分は切り上げ）、検証は 2 件
        self.assertEqual(split_counts(5, 0.5), (3, 2))

    # 拒否系: 件数・比率の範囲外と型違いを拒否すること

    def test_rejects_negative_total(self):
        # 全件数が負なら ValueError
        with self.assertRaises(ValueError):
            split_counts(-1, 0.5)

    def test_rejects_ratio_out_of_range(self):
        # 比率が 1 以上、または 0 以下、または NaN なら ValueError
        with self.assertRaises(ValueError):
            split_counts(10, 1.0)
        with self.assertRaises(ValueError):
            split_counts(10, 0.0)
        with self.assertRaises(ValueError):
            split_counts(10, float("nan"))

    def test_rejects_bool_ratio(self):
        # bool は数値として扱わず TypeError
        with self.assertRaises(TypeError):
            split_counts(10, True)


if __name__ == "__main__":
    unittest.main()
