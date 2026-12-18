import json
import os
import unittest

from neo_offload_mode_text import neo_offload_mode_text

# 検査対象のソースファイル
SRC = os.path.join(os.path.dirname(os.path.abspath(__file__)), "neo_offload_mode_text.py")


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

    def test_gpu_text(self):
        self.assertEqual(neo_offload_mode_text("gpu"), "GPU")

    def test_cpu_text(self):
        self.assertEqual(neo_offload_mode_text("cpu"), "CPU")

    def test_disk_text(self):
        self.assertEqual(neo_offload_mode_text("disk"), "ディスク退避")

    def test_same_input_same_output(self):
        self.assertEqual(neo_offload_mode_text("gpu"), neo_offload_mode_text("gpu"))

    def test_result_is_str(self):
        self.assertIsInstance(neo_offload_mode_text("cpu"), str)

    def test_all_modes_are_distinct(self):
        texts = {neo_offload_mode_text(m) for m in ("gpu", "cpu", "disk")}
        self.assertEqual(len(texts), 3)

    def test_json_comment_parses(self):
        comment = _json_comment("neo_offload_mode_text")
        self.assertIn("責務", comment)
        self.assertIn("エラー", comment)

    def test_disk_is_not_cpu(self):
        self.assertNotEqual(neo_offload_mode_text("disk"), neo_offload_mode_text("cpu"))


class AbnormalTest(unittest.TestCase):
    # 異常系の試験

    def test_upper_case_is_value_error(self):
        with self.assertRaises(ValueError):
            neo_offload_mode_text("GPU")

    def test_empty_is_value_error(self):
        with self.assertRaises(ValueError):
            neo_offload_mode_text("")

    def test_unknown_is_value_error(self):
        with self.assertRaises(ValueError):
            neo_offload_mode_text("ssd")

    def test_trailing_space_is_value_error(self):
        with self.assertRaises(ValueError):
            neo_offload_mode_text("gpu ")

    def test_none_is_type_error(self):
        with self.assertRaises(TypeError):
            neo_offload_mode_text(None)

    def test_int_is_type_error(self):
        with self.assertRaises(TypeError):
            neo_offload_mode_text(1)

    def test_list_is_type_error(self):
        with self.assertRaises(TypeError):
            neo_offload_mode_text(["gpu"])

    def test_bool_is_type_error(self):
        with self.assertRaises(TypeError):
            neo_offload_mode_text(True)


if __name__ == "__main__":
    unittest.main()
