import copy
import unittest

import wire_child_terms


# 子ども向けの語の検査を、パラメータ辞書経由で呼ぶ処理の試験。
class TestWireChildTerms(unittest.TestCase):

    # 処理の名前が期待どおりであることを確かめる。
    def test_op_name(self):
        self.assertEqual(wire_child_terms.OP_NAME, "utility_child_terms_op")

    # 通常の呼び出しで found を含む dict が返ることを確かめる。
    def test_normal_call_returns_found(self):
        result = wire_child_terms.run({"text": "本文です"})
        self.assertIsInstance(result, dict)
        self.assertIn("found", result)

    # 辞書以外の入力で TypeError になることを確かめる。
    def test_non_dict_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire_child_terms.run("本文です")

    # text が無い時に ValueError になることを確かめる。
    def test_missing_text_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire_child_terms.run({"terms": []})

    # 入力の dict が呼び出し後も変わらないことを確かめる。
    def test_input_not_mutated(self):
        params = {"text": "殺す", "terms": [{"ban": "殺す", "prefer": "やさしい言い方"}]}
        before = copy.deepcopy(params)
        wire_child_terms.run(params)
        self.assertEqual(params, before)


if __name__ == "__main__":
    unittest.main()
