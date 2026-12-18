import unittest

from neo_agent_tool_arg_count_text import neo_agent_tool_arg_count_text


class NeoAgentToolArgCountTextTest(unittest.TestCase):
    # 0 は「引数なし」、1 以上は「引数 N 個」になることを確かめる
    def test_zero_is_no_args(self):
        self.assertEqual(neo_agent_tool_arg_count_text(0), "引数なし")

    def test_positive_count_is_formatted(self):
        self.assertEqual(neo_agent_tool_arg_count_text(1), "引数 1 個")
        self.assertEqual(neo_agent_tool_arg_count_text(12), "引数 12 個")

    def test_rejects_negative_with_value_error(self):
        with self.assertRaises(ValueError):
            neo_agent_tool_arg_count_text(-1)

    def test_rejects_wrong_type_and_bool(self):
        with self.assertRaises(TypeError):
            neo_agent_tool_arg_count_text("2")
        with self.assertRaises(TypeError):
            neo_agent_tool_arg_count_text(False)


if __name__ == "__main__":
    unittest.main()
