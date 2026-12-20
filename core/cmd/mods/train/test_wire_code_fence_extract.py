"""wire_code_fence_extract の配信 op の試験です。"""

import unittest

from wire_code_fence_extract import OP_NAME, run


class WireCodeFenceExtractTest(unittest.TestCase):
    # 試験の共通の前提を確かめる

    def test_op_name(self):
        # 配信 op の名前が仕様どおりか確かめる
        self.assertEqual(OP_NAME, "utility_code_fence_extract_op")

    def test_single_fenced_block_returns_blocks_key(self):
        # 囲みが1つある Markdown で blocks キーを持つ dict が返るか確かめる
        markdown = "説明\n```python\nprint(1)\n```\n"
        result = run({"markdown": markdown})
        self.assertIsInstance(result, dict)
        self.assertIn("blocks", result)
        # code_fence_extract の結果（blocks キーの dict）がそのまま入っている
        inner = result["blocks"]
        self.assertEqual(len(inner["blocks"]), 1)
        self.assertEqual(inner["blocks"][0]["lang"], "python")
        self.assertEqual(inner["blocks"][0]["body"], "print(1)")
        self.assertTrue(inner["blocks"][0]["closed"])

    def test_non_dict_input_raises_type_error(self):
        # dict 以外の入力は TypeError になるか確かめる
        with self.assertRaises(TypeError):
            run("```\nx\n```")
        with self.assertRaises(TypeError):
            run(None)

    def test_missing_markdown_raises_value_error(self):
        # markdown キーが無ければ ValueError になるか確かめる
        with self.assertRaises(ValueError):
            run({})

    def test_input_dict_is_not_mutated(self):
        # 入力の dict の中身が呼び出し後も変わらないか確かめる
        params = {"markdown": "```\nabc\n```"}
        before = dict(params)
        run(params)
        self.assertEqual(params, before)


if __name__ == "__main__":
    unittest.main()
