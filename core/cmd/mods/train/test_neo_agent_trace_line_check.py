# neo_agent_trace_line_check（U9262）の試験。標準ライブラリの unittest だけを使う。
# {"責務":{"module":"記録の 1 行の空・長さの検査と型の拒否を試験する"}}
import unittest

from neo_agent_trace_line_check import neo_agent_trace_line_check


class NeoAgentTraceLineCheckTest(unittest.TestCase):
    # {"責務":{"NeoAgentTraceLineCheckTest":"neo_agent_trace_line_check の ok と problems を試験する"}}

    # 試験名: 通常の行は ok になる
    def test_normal_line_is_ok(self):
        self.assertEqual(neo_agent_trace_line_check("abc"), {"ok": True, "problems": []})

    # 試験名: 空の行と空白だけの行は problems に入る
    def test_empty_or_blank_is_not_ok(self):
        for line in ("", "   "):
            with self.subTest(line=line):
                result = neo_agent_trace_line_check(line)
                self.assertFalse(result["ok"])
                self.assertEqual(len(result["problems"]), 1)

    # 試験名: 2000 文字ちょうどは ok、2001 文字は problems に入る
    def test_length_limit_is_2000(self):
        self.assertTrue(neo_agent_trace_line_check("a" * 2000)["ok"])
        result = neo_agent_trace_line_check("a" * 2001)
        self.assertFalse(result["ok"])
        self.assertEqual(len(result["problems"]), 1)

    # 試験名: str 以外の型は TypeError になる
    def test_non_str_raises_type_error(self):
        for value in (None, 10, False):
            with self.subTest(value=value):
                with self.assertRaises(TypeError):
                    neo_agent_trace_line_check(value)


if __name__ == "__main__":
    unittest.main()
