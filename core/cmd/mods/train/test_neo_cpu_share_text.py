import json
import os
import unittest

from neo_cpu_share_text import neo_cpu_share_text

# 検査対象のソースファイル
SRC = os.path.join(os.path.dirname(os.path.abspath(__file__)), "neo_cpu_share_text.py")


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

    def test_lower_bound(self):
        self.assertEqual(neo_cpu_share_text(1), "CPU 使用 1%")

    def test_upper_bound(self):
        self.assertEqual(neo_cpu_share_text(100), "CPU 使用 100%")

    def test_middle_value(self):
        self.assertEqual(neo_cpu_share_text(50), "CPU 使用 50%")

    def test_ninety_nine(self):
        self.assertEqual(neo_cpu_share_text(99), "CPU 使用 99%")

    def test_two(self):
        self.assertEqual(neo_cpu_share_text(2), "CPU 使用 2%")

    def test_ten(self):
        self.assertEqual(neo_cpu_share_text(10), "CPU 使用 10%")

    def test_result_is_str(self):
        self.assertIsInstance(neo_cpu_share_text(30), str)

    def test_json_comment_parses(self):
        comment = _json_comment("neo_cpu_share_text")
        self.assertIn("責務", comment)
        self.assertIn("エラー", comment)


class AbnormalTest(unittest.TestCase):
    # 異常系の試験

    def test_zero_is_value_error(self):
        with self.assertRaises(ValueError):
            neo_cpu_share_text(0)

    def test_101_is_value_error(self):
        with self.assertRaises(ValueError):
            neo_cpu_share_text(101)

    def test_negative_is_value_error(self):
        with self.assertRaises(ValueError):
            neo_cpu_share_text(-1)

    def test_large_is_value_error(self):
        with self.assertRaises(ValueError):
            neo_cpu_share_text(1000)

    def test_bool_is_type_error(self):
        with self.assertRaises(TypeError):
            neo_cpu_share_text(True)

    def test_float_is_type_error(self):
        with self.assertRaises(TypeError):
            neo_cpu_share_text(50.0)

    def test_str_is_type_error(self):
        with self.assertRaises(TypeError):
            neo_cpu_share_text("50")

    def test_none_is_type_error(self):
        with self.assertRaises(TypeError):
            neo_cpu_share_text(None)


if __name__ == "__main__":
    unittest.main()
