import unittest

from neo_code_fence_count_text import code_fence_count_text


class CodeFenceCountTextTest(unittest.TestCase):
    # 正常系: 対になった「```」の数え方を確認する

    def test_no_fence(self):
        self.assertEqual(code_fence_count_text("本文だけ"), "コードブロック 0 個")

    def test_empty_string(self):
        self.assertEqual(code_fence_count_text(""), "コードブロック 0 個")

    def test_one_block(self):
        self.assertEqual(code_fence_count_text("```\nx\n```"), "コードブロック 1 個")

    def test_two_blocks(self):
        text = "```py\na\n```\n文\n```\nb\n```"
        self.assertEqual(code_fence_count_text(text), "コードブロック 2 個")

    def test_three_blocks(self):
        text = "```\n```\n```\n```\n```\n```"
        self.assertEqual(code_fence_count_text(text), "コードブロック 3 個")

    def test_fence_with_language_name(self):
        text = "```python\nprint(1)\n```"
        self.assertEqual(code_fence_count_text(text), "コードブロック 1 個")

    def test_inline_single_backtick_not_counted(self):
        self.assertEqual(code_fence_count_text("`a` と `b`"), "コードブロック 0 個")

    def test_block_with_inline_code_inside(self):
        text = "```\n`x`\n```"
        self.assertEqual(code_fence_count_text(text), "コードブロック 1 個")


class CodeFenceCountTextErrorTest(unittest.TestCase):
    # 異常系: 奇数の出現と型違いを確認する

    def test_single_fence_raises_value_error(self):
        with self.assertRaises(ValueError):
            code_fence_count_text("```")

    def test_three_fences_raise_value_error(self):
        with self.assertRaises(ValueError):
            code_fence_count_text("```\n```\n```")

    def test_unclosed_block_raises_value_error(self):
        with self.assertRaises(ValueError):
            code_fence_count_text("```py\nprint(1)")

    def test_four_backticks_count_as_one_raises_value_error(self):
        with self.assertRaises(ValueError):
            code_fence_count_text("````")

    def test_none_raises_type_error(self):
        with self.assertRaises(TypeError):
            code_fence_count_text(None)

    def test_int_raises_type_error(self):
        with self.assertRaises(TypeError):
            code_fence_count_text(2)

    def test_bytes_raises_type_error(self):
        with self.assertRaises(TypeError):
            code_fence_count_text(b"```")

    def test_list_raises_type_error(self):
        with self.assertRaises(TypeError):
            code_fence_count_text(["```", "```"])


if __name__ == "__main__":
    unittest.main()
