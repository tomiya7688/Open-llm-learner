import json
import os
import unittest

from neo_swap_limit_check import neo_swap_limit_check

# 検査対象のソースファイル
SRC = os.path.join(os.path.dirname(os.path.abspath(__file__)), "neo_swap_limit_check.py")


def _json_comment(name):
    # 宣言直前の「# 」行を外して JSON として解析する
    with open(SRC, encoding="utf-8") as f:
        lines = f.read().splitlines()
    for i, line in enumerate(lines):
        if line.startswith(f"def {name}("):
            return json.loads(lines[i - 1][2:])
    raise AssertionError("def が見つかりません")


class NormalTest(unittest.TestCase):
    # 正常系の試験

    def test_below_limit_is_ok(self):
        self.assertEqual(neo_swap_limit_check(3.0, 4.0), "ok")

    def test_equal_limit_is_ok(self):
        self.assertEqual(neo_swap_limit_check(4.0, 4.0), "ok")

    def test_over_limit_is_exceeded(self):
        self.assertEqual(neo_swap_limit_check(5.0, 4.0), "上限を超える")

    def test_zero_both_is_ok(self):
        self.assertEqual(neo_swap_limit_check(0.0, 0.0), "ok")

    def test_zero_offload_is_ok(self):
        self.assertEqual(neo_swap_limit_check(0, 1.0), "ok")

    def test_int_inputs_are_accepted(self):
        self.assertEqual(neo_swap_limit_check(2, 3), "ok")

    def test_slightly_over_is_exceeded(self):
        self.assertEqual(neo_swap_limit_check(4.5, 4.4), "上限を超える")

    def test_result_is_str(self):
        self.assertIsInstance(neo_swap_limit_check(1.0, 2.0), str)

    def test_json_comment_parses(self):
        comment = _json_comment("neo_swap_limit_check")
        self.assertIn("責務", comment)
        self.assertIn("エラー", comment)


class AbnormalTest(unittest.TestCase):
    # 異常系の試験

    def test_bool_offload_is_type_error(self):
        with self.assertRaises(TypeError):
            neo_swap_limit_check(True, 1.0)

    def test_bool_limit_is_type_error(self):
        with self.assertRaises(TypeError):
            neo_swap_limit_check(1.0, False)

    def test_str_is_type_error(self):
        with self.assertRaises(TypeError):
            neo_swap_limit_check("1", 1.0)

    def test_none_is_type_error(self):
        with self.assertRaises(TypeError):
            neo_swap_limit_check(None, 1.0)

    def test_list_is_type_error(self):
        with self.assertRaises(TypeError):
            neo_swap_limit_check(1.0, [2.0])

    def test_negative_offload_is_value_error(self):
        with self.assertRaises(ValueError):
            neo_swap_limit_check(-1.0, 1.0)

    def test_negative_limit_is_value_error(self):
        with self.assertRaises(ValueError):
            neo_swap_limit_check(1.0, -1.0)

    def test_nan_is_value_error(self):
        with self.assertRaises(ValueError):
            neo_swap_limit_check(float("nan"), 1.0)

    def test_inf_is_value_error(self):
        with self.assertRaises(ValueError):
            neo_swap_limit_check(1.0, float("inf"))


if __name__ == "__main__":
    unittest.main()
