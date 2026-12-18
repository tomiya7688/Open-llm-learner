# neo_agent_trace_line_text（U9261）の試験。標準ライブラリの unittest だけを使う。
# {"責務":{"module":"記録の 1 行に接頭辞を付ける処理と、型・空白の拒否を試験する"}}
import unittest

from neo_agent_trace_line_text import neo_agent_trace_line_text


class NeoAgentTraceLineTextTest(unittest.TestCase):
    # {"責務":{"NeoAgentTraceLineTextTest":"neo_agent_trace_line_text の結果と拒否する入力を試験する"}}

    # 試験名: 通常の行に接頭辞が付く
    def test_adds_prefix(self):
        self.assertEqual(neo_agent_trace_line_text("abc"), "[記録] abc")

    # 試験名: 日本語の行もそのまま残る
    def test_keeps_japanese_text(self):
        self.assertEqual(neo_agent_trace_line_text("学習を開始"), "[記録] 学習を開始")

    # 試験名: 空の行は ValueError になる
    def test_empty_raises_value_error(self):
        with self.assertRaises(ValueError):
            neo_agent_trace_line_text("")

    # 試験名: 空白だけの行は ValueError になる
    def test_whitespace_only_raises_value_error(self):
        with self.assertRaises(ValueError):
            neo_agent_trace_line_text("  \t ")

    # 試験名: str 以外の型は TypeError になる（bool や bytes を含む）
    def test_non_str_raises_type_error(self):
        for value in (None, 1, True, b"abc", ["abc"]):
            with self.subTest(value=value):
                with self.assertRaises(TypeError):
                    neo_agent_trace_line_text(value)


if __name__ == "__main__":
    unittest.main()
