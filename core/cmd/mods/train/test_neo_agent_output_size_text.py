# neo_agent_output_size_text（U9250）の試験。標準ライブラリの unittest だけを使う。
# {"責務":{"module":"手順の出力の文字数の文言、空の出力の扱い、型の検査を試験する"}}
import unittest

from neo_agent_output_size_text import neo_agent_output_size_text


class NeoAgentOutputSizeTextTest(unittest.TestCase):
    # 正常系: 文字数を「出力 N 文字」にする

    def test_count_is_shown(self):
        self.assertEqual(neo_agent_output_size_text("abcde"), "出力 5 文字")

    def test_single_char(self):
        self.assertEqual(neo_agent_output_size_text("あ"), "出力 1 文字")

    # 空の出力は「出力なし」

    def test_empty_is_none_text(self):
        self.assertEqual(neo_agent_output_size_text(""), "出力なし")

    # 型違いは TypeError（None を含む）

    def test_none_is_type_error(self):
        with self.assertRaises(TypeError):
            neo_agent_output_size_text(None)

    def test_int_is_type_error(self):
        with self.assertRaises(TypeError):
            neo_agent_output_size_text(3)


if __name__ == "__main__":
    unittest.main()
