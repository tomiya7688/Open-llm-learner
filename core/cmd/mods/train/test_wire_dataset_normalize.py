"""wire_dataset_normalize.run と OP_NAME の単体試験。"""

import copy
import unittest

from wire_dataset_normalize import OP_NAME, run


class WireDatasetNormalizeTest(unittest.TestCase):
    """run の入出力と例外、入力の非変更を確かめる試験。"""

    # OP_NAME の値が仕様どおりかを確かめる。
    def test_op_name(self):
        self.assertEqual(OP_NAME, "utility_dataset_normalize_op")

    # 通常の呼び出しで、"lines" を持つ dict が返り、その値が list であることを確かめる。
    def test_normal_call_returns_lines_list(self):
        result = run({"lines": ["a", "b"]})
        self.assertIsInstance(result, dict)
        self.assertIn("lines", result)
        self.assertIsInstance(result["lines"], list)
        self.assertEqual(result["lines"], ["a", "b"])

    # dedupe の既定値（真）で、重複行が一つに減ることを確かめる。
    def test_dedupe_removes_repeated_line(self):
        result = run({"lines": ["x", "x", "y"]})
        self.assertEqual(result["lines"], ["x", "y"])

    # dedupe を偽にすると、重複行が残ることを確かめる。
    def test_dedupe_false_keeps_repeated_line(self):
        result = run({"lines": ["x", "x"], "dedupe": False})
        self.assertEqual(result["lines"], ["x", "x"])

    # dict 以外の入力で TypeError になることを確かめる。
    def test_non_dict_raises_type_error(self):
        with self.assertRaises(TypeError):
            run(["lines"])
        with self.assertRaises(TypeError):
            run("lines")

    # "lines" が無い dict で ValueError になることを確かめる。
    def test_missing_lines_raises_value_error(self):
        with self.assertRaises(ValueError):
            run({"dedupe": True})

    # 入力 dict が呼び出し後も変わらないことを確かめる。
    def test_input_dict_is_not_mutated(self):
        params = {"lines": [" a ", "a", ""], "dedupe": True, "collapse": False}
        before = copy.deepcopy(params)
        run(params)
        self.assertEqual(params, before)


if __name__ == "__main__":
    unittest.main()
