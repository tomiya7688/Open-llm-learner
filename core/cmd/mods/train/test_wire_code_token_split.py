"""wire_code_token_split モジュールの単体試験です。"""

import copy
import unittest

import code_token_split
import wire_code_token_split


class TestWireCodeTokenSplit(unittest.TestCase):
    # OP_NAME の値が仕様どおりかを確認する
    def test_op_name(self):
        self.assertEqual(wire_code_token_split.OP_NAME, "utility_code_token_split_op")

    # 通常の入力で tokens キーを持つ辞書が返ることを確認する
    def test_normal_call_returns_tokens(self):
        result = wire_code_token_split.run({"text": "x = 1"})
        self.assertIsInstance(result, dict)
        self.assertIn("tokens", result)
        # code_token_split の戻り値をそのまま包むので、内側も同じ結果であることを確認する
        self.assertEqual(result["tokens"], code_token_split.code_token_split("x = 1")["tokens"])

    # 辞書以外の入力で TypeError になることを確認する
    def test_non_dict_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire_code_token_split.run("x = 1")
        with self.assertRaises(TypeError):
            wire_code_token_split.run(None)

    # text キーが無い入力で ValueError になることを確認する
    def test_missing_text_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire_code_token_split.run({})

    # 入力辞書が呼び出し後も変わらないことを確認する
    def test_input_not_mutated(self):
        params = {"text": "a + b", "extra": 1}
        original = copy.deepcopy(params)
        wire_code_token_split.run(params)
        self.assertEqual(params, original)


if __name__ == "__main__":
    unittest.main()
