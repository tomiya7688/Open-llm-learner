"""wire_close_brackets_suffix の配信 op の振る舞いを確かめる試験です。"""

import copy
import unittest

import wire_close_brackets_suffix


class TestWireCloseBracketsSuffix(unittest.TestCase):
    """配信 op run と OP_NAME の試験をまとめるクラスです。"""

    def test_op_name(self):
        # OP_NAME の値が規定どおりかを確かめます。
        self.assertEqual(wire_close_brackets_suffix.OP_NAME, "utility_close_brackets_suffix_op")

    def test_normal_call_returns_suffix_key(self):
        # 正常な入力で dict と suffix キーが返ることを確かめます。
        out = wire_close_brackets_suffix.run({"text": '{"a": [1, 2'})
        self.assertIsInstance(out, dict)
        self.assertIn("suffix", out)
        self.assertEqual(out["suffix"]["判定"], "open")
        self.assertEqual(out["suffix"]["足りない閉じ括弧"], "]}")

    def test_non_dict_raises_type_error(self):
        # dict でない入力は TypeError になることを確かめます。
        with self.assertRaises(TypeError):
            wire_close_brackets_suffix.run("(a")
        with self.assertRaises(TypeError):
            wire_close_brackets_suffix.run(None)

    def test_missing_text_raises_value_error(self):
        # text が無い入力は ValueError になることを確かめます。
        with self.assertRaises(ValueError):
            wire_close_brackets_suffix.run({})

    def test_input_not_mutated(self):
        # 呼び出し後も入力 dict が変わらないことを確かめます。
        params = {"text": "(a[b"}
        before = copy.deepcopy(params)
        wire_close_brackets_suffix.run(params)
        self.assertEqual(params, before)


if __name__ == "__main__":
    unittest.main()
