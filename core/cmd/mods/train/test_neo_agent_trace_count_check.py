# neo_agent_trace_count_check（U9264）の試験。標準ライブラリの unittest だけを使う。
# {"責務":{"module":"記録の件数の範囲（0 以上 10000 以下）の検査と型の拒否を試験する"}}
import unittest

from neo_agent_trace_count_check import neo_agent_trace_count_check


class NeoAgentTraceCountCheckTest(unittest.TestCase):
    # {"責務":{"NeoAgentTraceCountCheckTest":"neo_agent_trace_count_check の ok と problems を試験する"}}

    # 試験名: 範囲の両端は ok になる
    def test_bounds_are_ok(self):
        for count in (0, 10000):
            with self.subTest(count=count):
                self.assertEqual(neo_agent_trace_count_check(count), {"ok": True, "problems": []})

    # 試験名: 範囲外は problems に入る
    def test_out_of_range_is_not_ok(self):
        for count in (-1, 10001):
            with self.subTest(count=count):
                result = neo_agent_trace_count_check(count)
                self.assertFalse(result["ok"])
                self.assertEqual(len(result["problems"]), 1)

    # 試験名: int 以外（bool と小数を含む）は TypeError になる
    def test_non_int_raises_type_error(self):
        for value in (True, 1.5, "5"):
            with self.subTest(value=value):
                with self.assertRaises(TypeError):
                    neo_agent_trace_count_check(value)


if __name__ == "__main__":
    unittest.main()
