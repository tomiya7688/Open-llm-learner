# 判断: 純粋関数。副作用なし。
# 試験: neo_agent_timeout_label の正常系・エラーを確認する
import unittest
from neo_agent_timeout_label import neo_agent_timeout_label


class TestNeoAgentTimeoutLabel(unittest.TestCase):
    # short は「短い」
    def test_short(self):
        self.assertEqual(neo_agent_timeout_label("short"), "短い")

    # normal は「標準」
    def test_normal(self):
        self.assertEqual(neo_agent_timeout_label("normal"), "標準")

    # long は「長い」
    def test_long(self):
        self.assertEqual(neo_agent_timeout_label("long"), "長い")

    # 定義外の文字列は ValueError
    def test_unknown_raises_value_error(self):
        with self.assertRaises(ValueError):
            neo_agent_timeout_label("forever")

    # str 以外は TypeError
    def test_non_str_raises_type_error(self):
        with self.assertRaises(TypeError):
            neo_agent_timeout_label(None)


if __name__ == "__main__":
    unittest.main()
