"""wire_char_split の run と OP_NAME を検査する単体試験。"""

import copy
import unittest

from wire_char_split import OP_NAME, run


class TestWireCharSplit(unittest.TestCase):
    # OP_NAME が仕様どおりの値であることを確かめる
    def test_op_name_value(self):
        self.assertEqual(OP_NAME, "utility_char_split_op")

    # split モードで chars キーに1文字ずつの列が返ることを確かめる
    def test_split_mode_returns_chars(self):
        result = run({"text": "あい", "mode": "split"})
        self.assertIn("chars", result)
        self.assertEqual(result["chars"], ["あ", "い"])

    # mode を省略した時も split として動くことを確かめる
    def test_default_mode_is_split(self):
        result = run({"text": "ab"})
        self.assertEqual(result, {"chars": ["a", "b"]})

    # inventory モードで inventory キーに (文字, 回数) の列が返ることを確かめる
    def test_inventory_mode_returns_inventory(self):
        result = run({"text": "aab", "mode": "inventory"})
        self.assertIn("inventory", result)
        self.assertEqual(result["inventory"], [("a", 2), ("b", 1)])

    # 未知の mode は ValueError になることを確かめる
    def test_invalid_mode_raises_value_error(self):
        with self.assertRaises(ValueError):
            run({"text": "a", "mode": "unknown"})

    # dict 以外の入力は TypeError になることを確かめる
    def test_non_dict_input_raises_type_error(self):
        with self.assertRaises(TypeError):
            run("text")
        with self.assertRaises(TypeError):
            run(["a"])

    # text が無い時は ValueError になることを確かめる
    def test_missing_text_raises_value_error(self):
        with self.assertRaises(ValueError):
            run({"mode": "split"})

    # 入力の dict が書き換えられないことを確かめる
    def test_input_dict_not_mutated(self):
        params = {"text": "abc", "mode": "inventory"}
        original = copy.deepcopy(params)
        run(params)
        self.assertEqual(params, original)


if __name__ == "__main__":
    unittest.main()
