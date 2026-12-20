"""wire_markdown_check の配信 op の試験です。"""

import unittest

from wire_markdown_check import OP_NAME, run


class WireMarkdownCheckTest(unittest.TestCase):
    # 試験の共通の前提を確かめる

    def test_op_name(self):
        # 配信 op の名前が仕様どおりか確かめる
        self.assertEqual(OP_NAME, "utility_markdown_check_op")

    def test_valid_markdown_is_ok(self):
        # 崩れの無い Markdown は ok=True で返すか確かめる
        self.assertEqual(
            run({"text": "# 見出し\n\n| a | b |\n| - | - |\n| 1 | 2 |\n"}),
            {"ok": True, "errors": []},
        )

    def test_unclosed_fence_is_reported(self):
        # 閉じていないコードブロックをエラーとして返すか確かめる
        result = run({"text": "```python\nprint(1)\n"})
        self.assertFalse(result["ok"])
        self.assertIn("コードブロックが閉じていません", result["errors"])

    def test_table_column_mismatch_is_reported(self):
        # 列数の合わない表をエラーとして返すか確かめる
        result = run({"text": "| a | b |\n| 1 | 2 | 3 |\n"})
        self.assertFalse(result["ok"])
        self.assertEqual(len(result["errors"]), 1)

    def test_missing_text_key_raises_value_error(self):
        # text が無ければ ValueError にするか確かめる
        with self.assertRaises(ValueError):
            run({})
        with self.assertRaises(ValueError):
            run({"other": "x"})

    def test_params_not_dict_raises_type_error(self):
        # params が dict でなければ TypeError にするか確かめる
        with self.assertRaises(TypeError):
            run("# 見出し")
        with self.assertRaises(TypeError):
            run([("text", "x")])

    def test_non_str_text_raises_value_error(self):
        # text が str でなければ check_markdown の ValueError をそのまま伝えるか確かめる
        with self.assertRaises(ValueError):
            run({"text": 123})

    def test_params_not_modified(self):
        # 入力の dict を変更しないか確かめる
        params = {"text": "```\n"}
        run(params)
        self.assertEqual(params, {"text": "```\n"})


if __name__ == "__main__":
    unittest.main()
