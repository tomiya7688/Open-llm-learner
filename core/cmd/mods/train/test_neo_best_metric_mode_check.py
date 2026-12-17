import unittest

from neo_best_metric_mode_check import neo_best_metric_mode_check


class BestMetricModeCheckTest(unittest.TestCase):
    # 正常系: 許可された向きと結果の形を確認する

    def test_min_is_ok(self):
        self.assertTrue(neo_best_metric_mode_check("min")["ok"])

    def test_max_is_ok(self):
        self.assertTrue(neo_best_metric_mode_check("max")["ok"])

    def test_ok_result_has_empty_problems(self):
        self.assertEqual(neo_best_metric_mode_check("min")["problems"], [])

    def test_result_has_exactly_two_keys(self):
        self.assertEqual(set(neo_best_metric_mode_check("max").keys()), {"ok", "problems"})

    def test_min_result_exact_dict(self):
        self.assertEqual(neo_best_metric_mode_check("min"), {"ok": True, "problems": []})

    def test_max_result_exact_dict(self):
        self.assertEqual(neo_best_metric_mode_check("max"), {"ok": True, "problems": []})

    def test_ok_value_is_bool(self):
        self.assertIsInstance(neo_best_metric_mode_check("max")["ok"], bool)

    def test_each_call_returns_new_dict(self):
        first = neo_best_metric_mode_check("min")
        second = neo_best_metric_mode_check("min")
        self.assertIsNot(first, second)

    # 異常系: 未知の文字列と型違いを確認する

    def test_unknown_string_is_not_ok(self):
        self.assertFalse(neo_best_metric_mode_check("mean")["ok"])

    def test_uppercase_is_not_ok(self):
        self.assertFalse(neo_best_metric_mode_check("MIN")["ok"])

    def test_empty_string_is_not_ok(self):
        self.assertFalse(neo_best_metric_mode_check("")["ok"])

    def test_whitespace_is_not_ok(self):
        self.assertFalse(neo_best_metric_mode_check(" min")["ok"])

    def test_failure_message(self):
        self.assertEqual(
            neo_best_metric_mode_check("up")["problems"], ["向きは min か max"]
        )

    def test_none_raises_type_error(self):
        with self.assertRaises(TypeError):
            neo_best_metric_mode_check(None)

    def test_int_raises_type_error(self):
        with self.assertRaises(TypeError):
            neo_best_metric_mode_check(1)

    def test_bool_raises_type_error(self):
        with self.assertRaises(TypeError):
            neo_best_metric_mode_check(True)

    def test_list_raises_type_error(self):
        with self.assertRaises(TypeError):
            neo_best_metric_mode_check(["min"])


if __name__ == "__main__":
    unittest.main()
