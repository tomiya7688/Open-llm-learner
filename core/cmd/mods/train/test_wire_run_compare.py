"""wire_run_compare の配信 op の試験です。"""

import unittest

from wire_run_compare import OP_NAME, run


class WireRunCompareTest(unittest.TestCase):
    # 試験の共通の前提を確かめる

    def setUp(self):
        # 試験で使う 2 つの実行結果を用意する
        self.run_a = {"loss": 0.42}
        self.run_b = {"loss": 0.51}

    def test_op_name(self):
        # 配信 op の名前が仕様どおりか確かめる
        self.assertEqual(OP_NAME, "utility_run_compare_op")

    def test_normal_lower_is_better(self):
        # loss のように小さい方が良い指標で、A の方が良いと判定されるか確かめる
        result = run({"a": self.run_a, "b": self.run_b, "metric": "loss", "lower_is_better": True})
        self.assertEqual(
            result,
            {"result": "実行 A の loss は 0.42、実行 B は 0.51 で、A の方が良い結果です。"},
        )

    def test_normal_higher_is_better(self):
        # accuracy のように大きい方が良い指標で、B の方が良いと判定されるか確かめる
        result = run(
            {
                "a": {"accuracy": 0.8},
                "b": {"accuracy": 0.9},
                "metric": "accuracy",
                "lower_is_better": False,
            }
        )
        self.assertEqual(
            result,
            {"result": "実行 A の accuracy は 0.8、実行 B は 0.9 で、B の方が良い結果です。"},
        )

    def test_equal_values(self):
        # 同じ値なら差が無いことを返すか確かめる
        result = run({"a": {"loss": 1}, "b": {"loss": 1.0}, "metric": "loss", "lower_is_better": True})
        self.assertEqual(result, {"result": "差はありません。"})

    def test_missing_required_key_raises_value_error(self):
        # 必須キーが一つでも欠けると ValueError になり、欠けたキー名がメッセージに出るか確かめる
        for key in ("a", "b", "metric", "lower_is_better"):
            params = {"a": self.run_a, "b": self.run_b, "metric": "loss", "lower_is_better": True}
            del params[key]
            with self.subTest(missing=key):
                with self.assertRaises(ValueError) as ctx:
                    run(params)
                self.assertIn(key, str(ctx.exception))

    def test_empty_params_raises_value_error(self):
        # 空の dict は全ての必須キーが欠けているので ValueError になるか確かめる
        with self.assertRaises(ValueError):
            run({})

    def test_non_dict_params_raises_type_error(self):
        # dict でない入力は TypeError になるか確かめる
        for bad in (None, [], "params", 1):
            with self.subTest(bad=bad):
                with self.assertRaises(TypeError):
                    run(bad)

    def test_missing_metric_in_run_raises_value_error(self):
        # 実行結果に指標が無い場合は、compare_runs の ValueError をそのまま伝えるか確かめる
        with self.assertRaises(ValueError):
            run({"a": {"acc": 1}, "b": self.run_b, "metric": "loss", "lower_is_better": True})


if __name__ == "__main__":
    unittest.main()
