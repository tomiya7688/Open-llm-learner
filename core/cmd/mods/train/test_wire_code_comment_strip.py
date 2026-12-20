"""wire_code_comment_strip の単体試験。"""

import copy
import unittest

import wire_code_comment_strip


class WireCodeCommentStripTest(unittest.TestCase):
    # 操作名の値が固定の文字列であることを確認する
    def test_op_name_value(self):
        self.assertEqual(wire_code_comment_strip.OP_NAME, "utility_code_comment_strip_op")

    # 正しい入力で result キーを持つ dict が返ることを確認する
    def test_normal_call_returns_result_key(self):
        result = wire_code_comment_strip.run({"text": "x = 1  # memo", "language": "python"})
        self.assertIsInstance(result, dict)
        self.assertIn("result", result)
        self.assertEqual(result["result"]["removed"], 1)

    # dict 以外の入力で TypeError になることを確認する
    def test_non_dict_input_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire_code_comment_strip.run("x = 1")

    # language キーがない場合に ValueError になることを確認する
    def test_missing_language_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire_code_comment_strip.run({"text": "x = 1"})

    # 入力 dict が呼び出し後も変更されないことを確認する
    def test_input_dict_not_mutated(self):
        params = {"text": "x = 1  # memo", "language": "python"}
        snapshot = copy.deepcopy(params)
        wire_code_comment_strip.run(params)
        self.assertEqual(params, snapshot)


if __name__ == "__main__":
    unittest.main()
