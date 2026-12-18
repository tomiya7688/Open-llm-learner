# 判断: 純粋関数。副作用なし。
import unittest

from neo_chat_session_count_text import neo_chat_session_count_text


class NeoChatSessionCountTextTest(unittest.TestCase):
    # 正常系: 1 件以上は「N 件の会話」
    def test_count_text(self):
        self.assertEqual(neo_chat_session_count_text(3), "3 件の会話")
        self.assertEqual(neo_chat_session_count_text(1), "1 件の会話")

    # 境界: 0 件は「会話なし」
    def test_zero(self):
        self.assertEqual(neo_chat_session_count_text(0), "会話なし")

    # 型エラー: 文字列、None、float、bool は TypeError
    def test_type_error(self):
        for count in ["3", None, 1.0, False]:
            with self.assertRaises(TypeError):
                neo_chat_session_count_text(count)

    # 境界: 負の値は ValueError
    def test_negative_raises(self):
        with self.assertRaises(ValueError):
            neo_chat_session_count_text(-1)


if __name__ == "__main__":
    unittest.main()
