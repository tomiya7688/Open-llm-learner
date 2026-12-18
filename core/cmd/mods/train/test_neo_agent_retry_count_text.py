# neo_agent_retry_count_text（U9253）の試験。標準ライブラリの unittest だけを使う。
import unittest

from neo_agent_retry_count_text import neo_agent_retry_count_text


class NeoAgentRetryCountTextTest(unittest.TestCase):
    # 表示文字列、範囲外、型違い（bool を含む）の拒否を試験する

    # 試験名: 0 は「再試行なし」
    def test_zero_is_no_retry(self):
        self.assertEqual(neo_agent_retry_count_text(0), "再試行なし")

    # 試験名: 1 以上は「再試行 N 回」
    def test_positive_count_text(self):
        self.assertEqual(neo_agent_retry_count_text(1), "再試行 1 回")
        self.assertEqual(neo_agent_retry_count_text(3), "再試行 3 回")

    # 試験名: 負の値は ValueError
    def test_negative_raises_value_error(self):
        with self.assertRaises(ValueError):
            neo_agent_retry_count_text(-1)

    # 試験名: bool と文字列は TypeError
    def test_bool_and_string_raise_type_error(self):
        with self.assertRaises(TypeError):
            neo_agent_retry_count_text(True)
        with self.assertRaises(TypeError):
            neo_agent_retry_count_text("3")


if __name__ == "__main__":
    unittest.main()
