import json
import os
import unittest

from neo_ram_free_check import neo_ram_free_check

# 検査対象のソースファイル
SRC = os.path.join(os.path.dirname(os.path.abspath(__file__)), "neo_ram_free_check.py")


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

    def test_equal_is_ok(self):
        self.assertEqual(neo_ram_free_check(8.0, 8.0), "ok")

    def test_more_than_need_is_ok(self):
        self.assertEqual(neo_ram_free_check(16.0, 8.5), "ok")

    def test_short_is_shortage(self):
        self.assertEqual(neo_ram_free_check(4.0, 8.0), "メモリ不足")

    def test_zero_need_is_ok(self):
        self.assertEqual(neo_ram_free_check(0.0, 0.0), "ok")

    def test_int_inputs_are_accepted(self):
        self.assertEqual(neo_ram_free_check(16, 8), "ok")

    def test_just_below_need_is_shortage(self):
        self.assertEqual(neo_ram_free_check(7.99, 8.0), "メモリ不足")

    def test_zero_free_is_shortage(self):
        self.assertEqual(neo_ram_free_check(0, 1), "メモリ不足")

    def test_result_is_str(self):
        self.assertIsInstance(neo_ram_free_check(1.0, 1.0), str)

    def test_json_comment_parses(self):
        comment = _json_comment("neo_ram_free_check")
        self.assertIn("責務", comment)
        self.assertIn("エラー", comment)


class AbnormalTest(unittest.TestCase):
    # 異常系の試験

    def test_bool_free_is_type_error(self):
        with self.assertRaises(TypeError):
            neo_ram_free_check(True, 1.0)

    def test_bool_need_is_type_error(self):
        with self.assertRaises(TypeError):
            neo_ram_free_check(1.0, False)

    def test_str_is_type_error(self):
        with self.assertRaises(TypeError):
            neo_ram_free_check("8", 1.0)

    def test_none_is_type_error(self):
        with self.assertRaises(TypeError):
            neo_ram_free_check(None, 1.0)

    def test_list_is_type_error(self):
        with self.assertRaises(TypeError):
            neo_ram_free_check([1], 1.0)

    def test_negative_free_is_value_error(self):
        with self.assertRaises(ValueError):
            neo_ram_free_check(-1.0, 1.0)

    def test_negative_need_is_value_error(self):
        with self.assertRaises(ValueError):
            neo_ram_free_check(1.0, -0.5)

    def test_nan_is_value_error(self):
        with self.assertRaises(ValueError):
            neo_ram_free_check(float("nan"), 1.0)

    def test_inf_is_value_error(self):
        with self.assertRaises(ValueError):
            neo_ram_free_check(1.0, float("inf"))


if __name__ == "__main__":
    unittest.main()
