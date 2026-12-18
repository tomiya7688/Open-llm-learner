# 判断: 純粋関数。副作用なし。
import unittest

from neo_chat_session_name_check import neo_chat_session_name_check


class NeoChatSessionNameCheckTest(unittest.TestCase):
    # 正常系: 空でなく 80 字以下の名前は ok
    def test_valid_name_is_ok(self):
        self.assertEqual(neo_chat_session_name_check("朝の相談"), {"ok": True, "problems": []})

    # 境界: 80 字ちょうどは ok、81 字は「名前が不正」
    def test_length_boundary(self):
        self.assertTrue(neo_chat_session_name_check("あ" * 80)["ok"])
        result = neo_chat_session_name_check("あ" * 81)
        self.assertFalse(result["ok"])
        self.assertEqual(result["problems"], ["名前が不正"])

    # 境界: 空文字と空白だけの名前は「名前が不正」
    def test_empty_is_invalid(self):
        for name in ["", "   "]:
            result = neo_chat_session_name_check(name)
            self.assertFalse(result["ok"])
            self.assertEqual(result["problems"], ["名前が不正"])

    # 型エラー: None、int は TypeError
    def test_type_error(self):
        for name in [None, 1]:
            with self.assertRaises(TypeError):
                neo_chat_session_name_check(name)


if __name__ == "__main__":
    unittest.main()
