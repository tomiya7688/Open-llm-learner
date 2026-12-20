"""wire_bracket_balance の配信 op の振る舞いを確かめる試験です。"""

import copy
import unittest

import wire_bracket_balance


class TestWireBracketBalance(unittest.TestCase):
    """配信 op run と OP_NAME の試験をまとめるクラスです。"""

    def test_op_name(self):
        # OP_NAME の値が規定どおりかを確かめます。
        self.assertEqual(wire_bracket_balance.OP_NAME, "utility_bracket_balance_op")

    def test_normal_call_returns_result_key(self):
        # 正常な入力で dict と result キーが返ることを確かめます。
        out = wire_bracket_balance.run({"text": "(a[b])"})
        self.assertIsInstance(out, dict)
        self.assertIn("result", out)

    def test_non_dict_raises_type_error(self):
        # dict でない入力は TypeError になることを確かめます。
        with self.assertRaises(TypeError):
            wire_bracket_balance.run("(a)")
        with self.assertRaises(TypeError):
            wire_bracket_balance.run(None)

    def test_missing_text_raises_value_error(self):
        # text が無い入力は ValueError になることを確かめます。
        with self.assertRaises(ValueError):
            wire_bracket_balance.run({})

    def test_input_not_mutated(self):
        # 呼び出し後も入力 dict が変わらないことを確かめます。
        params = {"text": "(a[b]"}
        before = copy.deepcopy(params)
        wire_bracket_balance.run(params)
        self.assertEqual(params, before)


if __name__ == "__main__":
    unittest.main()
