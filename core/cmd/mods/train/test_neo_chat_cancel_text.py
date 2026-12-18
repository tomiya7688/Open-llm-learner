# 判断: 純粋関数。副作用なし。
import unittest

from neo_chat_cancel_text import neo_chat_cancel_text


class NeoChatCancelTextTest(unittest.TestCase):
    # 正常系: True は「中止した」、False は「続行中」
    def test_labels(self):
        self.assertEqual(neo_chat_cancel_text(True), "中止した")
        self.assertEqual(neo_chat_cancel_text(False), "続行中")

    # 型エラー: int の 1・0、文字列、None は bool ではないため TypeError
    def test_type_error(self):
        for value in [1, 0, "True", None]:
            with self.assertRaises(TypeError):
                neo_chat_cancel_text(value)


if __name__ == "__main__":
    unittest.main()
