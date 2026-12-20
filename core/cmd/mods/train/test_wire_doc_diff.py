# wire_doc_diff の試験。操作名、正常系、型と必須キーの検査、入力の非変更を確かめる。
import copy
import unittest

import wire_doc_diff


class WireDocDiffTest(unittest.TestCase):
    # 操作名の値が仕様どおりかを確かめる

    def test_op_name(self):
        # 操作名は utility_doc_diff_op
        self.assertEqual(wire_doc_diff.OP_NAME, "utility_doc_diff_op")

    def test_normal_call_returns_diff_key(self):
        # 正常な入力では diff キーを持つ辞書を返す
        result = wire_doc_diff.run({"old": "a\nb\n", "new": "a\nc\n"})
        self.assertIsInstance(result, dict)
        self.assertIn("diff", result)
        self.assertEqual(
            result["diff"],
            [
                {"kind": "same", "text": "a"},
                {"kind": "del", "text": "b"},
                {"kind": "add", "text": "c"},
            ],
        )

    def test_non_dict_raises_type_error(self):
        # 辞書でない入力は TypeError
        with self.assertRaises(TypeError):
            wire_doc_diff.run(["old", "new"])
        with self.assertRaises(TypeError):
            wire_doc_diff.run(None)

    def test_missing_new_raises_value_error(self):
        # new が無い時は ValueError
        with self.assertRaises(ValueError):
            wire_doc_diff.run({"old": "a\n"})

    def test_missing_old_raises_value_error(self):
        # old が無い時も ValueError
        with self.assertRaises(ValueError):
            wire_doc_diff.run({"new": "a\n"})

    def test_input_dict_is_not_mutated(self):
        # 入力の辞書は呼び出し後も同じ内容のまま
        params = {"old": "x\r\ny\n", "new": "x\nz"}
        before = copy.deepcopy(params)
        wire_doc_diff.run(params)
        self.assertEqual(params, before)


if __name__ == "__main__":
    unittest.main()
