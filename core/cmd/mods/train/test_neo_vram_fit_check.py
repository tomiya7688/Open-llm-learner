import json
import os
import unittest

from neo_vram_fit_check import neo_vram_fit_check

# 検査対象のソースファイル
SRC = os.path.join(os.path.dirname(os.path.abspath(__file__)), "neo_vram_fit_check.py")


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

    def test_well_below_is_ok(self):
        self.assertEqual(neo_vram_fit_check(6.0, 8.0), "ok")

    def test_ten_gb_nine_fits(self):
        self.assertEqual(neo_vram_fit_check(9.0, 10.0), "ok")

    def test_twenty_gb_eighteen_fits(self):
        self.assertEqual(neo_vram_fit_check(16.0, 20.0), "ok")

    def test_over_ratio_does_not_fit(self):
        self.assertEqual(neo_vram_fit_check(9.1, 10.0), "VRAM に収まらない")

    def test_just_over_eight_does_not_fit(self):
        self.assertEqual(neo_vram_fit_check(7.3, 8.0), "VRAM に収まらない")

    def test_zero_model_is_ok(self):
        self.assertEqual(neo_vram_fit_check(0, 8.0), "ok")

    def test_zero_both_is_ok(self):
        self.assertEqual(neo_vram_fit_check(0.0, 0.0), "ok")

    def test_model_equal_vram_does_not_fit(self):
        self.assertEqual(neo_vram_fit_check(5.0, 5.0), "VRAM に収まらない")

    def test_result_is_str(self):
        self.assertIsInstance(neo_vram_fit_check(1.0, 8.0), str)

    def test_json_comment_parses(self):
        comment = _json_comment("neo_vram_fit_check")
        self.assertIn("責務", comment)
        self.assertIn("エラー", comment)


class AbnormalTest(unittest.TestCase):
    # 異常系の試験

    def test_bool_model_is_type_error(self):
        with self.assertRaises(TypeError):
            neo_vram_fit_check(True, 8.0)

    def test_bool_vram_is_type_error(self):
        with self.assertRaises(TypeError):
            neo_vram_fit_check(1.0, False)

    def test_str_is_type_error(self):
        with self.assertRaises(TypeError):
            neo_vram_fit_check("6", 8.0)

    def test_none_is_type_error(self):
        with self.assertRaises(TypeError):
            neo_vram_fit_check(None, 8.0)

    def test_list_is_type_error(self):
        with self.assertRaises(TypeError):
            neo_vram_fit_check(1.0, [8.0])

    def test_negative_model_is_value_error(self):
        with self.assertRaises(ValueError):
            neo_vram_fit_check(-1.0, 8.0)

    def test_negative_vram_is_value_error(self):
        with self.assertRaises(ValueError):
            neo_vram_fit_check(1.0, -8.0)

    def test_nan_is_value_error(self):
        with self.assertRaises(ValueError):
            neo_vram_fit_check(float("nan"), 8.0)

    def test_inf_is_value_error(self):
        with self.assertRaises(ValueError):
            neo_vram_fit_check(1.0, float("inf"))


if __name__ == "__main__":
    unittest.main()
