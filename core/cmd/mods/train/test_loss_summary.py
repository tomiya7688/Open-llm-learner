"""summarize_loss の試験。"""

import unittest

from loss_summary import summarize_loss


class SummarizeLossTest(unittest.TestCase):
    # 空の列は件数 0、他は None になることを確認する。
    def test_empty_returns_zero_count_and_none(self):
        self.assertEqual(
            summarize_loss([]),
            {"count": 0, "min": None, "max": None, "last": None},
        )

    # 1 件だけの列では min・max・last が同じ値になることを確認する。
    def test_single_value(self):
        self.assertEqual(
            summarize_loss([0.5]),
            {"count": 1, "min": 0.5, "max": 0.5, "last": 0.5},
        )

    # 複数件で min・max・末尾の last が正しく求まることを確認する。
    def test_multiple_values(self):
        self.assertEqual(
            summarize_loss([2.0, 0.5, 1.5, 0.75]),
            {"count": 4, "min": 0.5, "max": 2.0, "last": 0.75},
        )

    # 整数の要素も数値として受け付け、結果が float になることを確認する。
    def test_int_values_are_accepted(self):
        result = summarize_loss([3, 1, 2])
        self.assertEqual(result["count"], 3)
        self.assertEqual(result["min"], 1.0)
        self.assertEqual(result["max"], 3.0)
        self.assertEqual(result["last"], 2.0)

    # inf は nan ではないため受け付けることを確認する。
    def test_inf_is_accepted(self):
        result = summarize_loss([1.0, float("inf")])
        self.assertEqual(result["max"], float("inf"))
        self.assertEqual(result["last"], float("inf"))

    # 文字列の要素は TypeError になることを確認する。
    def test_string_element_raises_type_error(self):
        with self.assertRaises(TypeError):
            summarize_loss([1.0, "0.5"])

    # None の要素は TypeError になることを確認する。
    def test_none_element_raises_type_error(self):
        with self.assertRaises(TypeError):
            summarize_loss([None])

    # bool の要素は TypeError になることを確認する。
    def test_bool_element_raises_type_error(self):
        with self.assertRaises(TypeError):
            summarize_loss([True])

    # nan の要素は ValueError になることを確認する。
    def test_nan_element_raises_value_error(self):
        with self.assertRaises(ValueError):
            summarize_loss([1.0, float("nan")])


if __name__ == "__main__":
    unittest.main()
