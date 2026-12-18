# neo_agent_trace_count_text（U9263）の試験。標準ライブラリの unittest だけを使う。
# {"責務":{"module":"記録の件数の表示文字列、負の数、型の拒否を試験する"}}
import unittest

from neo_agent_trace_count_text import neo_agent_trace_count_text


class NeoAgentTraceCountTextTest(unittest.TestCase):
    # {"責務":{"NeoAgentTraceCountTextTest":"neo_agent_trace_count_text の表示と拒否する入力を試験する"}}

    # 試験名: 0 件のときは「記録なし」になる
    def test_zero_is_no_record(self):
        self.assertEqual(neo_agent_trace_count_text(0), "記録なし")

    # 試験名: 1 件以上のときは「記録 N 件」になる
    def test_positive_count_text(self):
        self.assertEqual(neo_agent_trace_count_text(1), "記録 1 件")
        self.assertEqual(neo_agent_trace_count_text(10000), "記録 10000 件")

    # 試験名: 負の数は ValueError になる
    def test_negative_raises_value_error(self):
        with self.assertRaises(ValueError):
            neo_agent_trace_count_text(-1)

    # 試験名: int 以外（bool を含む）は TypeError になる
    def test_non_int_raises_type_error(self):
        for value in (True, False, "3", 1.0, None):
            with self.subTest(value=value):
                with self.assertRaises(TypeError):
                    neo_agent_trace_count_text(value)


if __name__ == "__main__":
    unittest.main()
