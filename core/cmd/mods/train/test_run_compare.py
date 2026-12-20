"""run_compare.compare_runs の単体試験。"""

import unittest

from run_compare import compare_runs


class CompareRunsTest(unittest.TestCase):
    # 低いほど良い: loss のように値が小さい方が良い場合、小さい実行 A を良いとする。
    def test_lower_is_better_picks_smaller_value_a(self):
        a = {"loss": 0.42}
        b = {"loss": 0.51}
        self.assertEqual(
            compare_runs(a, b, "loss", True),
            "実行 A の loss は 0.42、実行 B は 0.51 で、A の方が良い結果です。",
        )

    # 低いほど良い: 実行 B の方が小さい場合は B を良いとする。
    def test_lower_is_better_picks_smaller_value_b(self):
        a = {"loss": 0.51}
        b = {"loss": 0.42}
        self.assertEqual(
            compare_runs(a, b, "loss", True),
            "実行 A の loss は 0.51、実行 B は 0.42 で、B の方が良い結果です。",
        )

    # 高いほど良い: accuracy のように値が大きい方が良い場合、大きい実行 B を良いとする。
    def test_higher_is_better_picks_larger_value_b(self):
        a = {"accuracy": 0.80}
        b = {"accuracy": 0.91}
        self.assertEqual(
            compare_runs(a, b, "accuracy", False),
            "実行 A の accuracy は 0.8、実行 B は 0.91 で、B の方が良い結果です。",
        )

    # 高いほど良い: 実行 A の方が大きい場合は A を良いとする。
    def test_higher_is_better_picks_larger_value_a(self):
        a = {"accuracy": 0.95}
        b = {"accuracy": 0.90}
        self.assertEqual(
            compare_runs(a, b, "accuracy", False),
            "実行 A の accuracy は 0.95、実行 B は 0.9 で、A の方が良い結果です。",
        )

    # 同値: 同じ値なら、良い方を決めず「差はありません。」を返す。
    def test_equal_values_return_no_difference(self):
        self.assertEqual(
            compare_runs({"loss": 0.5}, {"loss": 0.5}, "loss", True),
            "差はありません。",
        )

    # 整数: int と float を混ぜても数値として比べられる。
    def test_accepts_int_values(self):
        self.assertEqual(
            compare_runs({"steps": 100}, {"steps": 200}, "steps", True),
            "実行 A の steps は 100、実行 B は 200 で、A の方が良い結果です。",
        )

    # 指標が無い: 片方に指標が無ければ ValueError。
    def test_missing_metric_in_a_raises_value_error(self):
        with self.assertRaises(ValueError):
            compare_runs({"accuracy": 0.9}, {"loss": 0.5}, "loss", True)

    # 指標が無い: 実行 B に指標が無い場合も ValueError。
    def test_missing_metric_in_b_raises_value_error(self):
        with self.assertRaises(ValueError):
            compare_runs({"loss": 0.5}, {"accuracy": 0.9}, "loss", True)

    # 非数値: 指標の値が文字列なら TypeError。
    def test_non_numeric_value_raises_type_error(self):
        with self.assertRaises(TypeError):
            compare_runs({"loss": "0.4"}, {"loss": 0.5}, "loss", True)

    # 非数値: bool は数値として扱わず TypeError。
    def test_bool_value_raises_type_error(self):
        with self.assertRaises(TypeError):
            compare_runs({"loss": True}, {"loss": 0.5}, "loss", True)

    # 非 dict: 実行結果が dict でなければ TypeError。
    def test_non_dict_run_raises_type_error(self):
        with self.assertRaises(TypeError):
            compare_runs([("loss", 0.5)], {"loss": 0.5}, "loss", True)


if __name__ == "__main__":
    unittest.main()
