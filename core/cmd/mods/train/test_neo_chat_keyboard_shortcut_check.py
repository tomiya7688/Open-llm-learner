# 判断: 純粋関数の試験。副作用なし。
import unittest

from neo_chat_keyboard_shortcut_check import neo_chat_keyboard_shortcut_check


class NeoChatKeyboardShortcutCheckTest(unittest.TestCase):
    # 試験: 空でなく 32 文字以下（境界値 1 と 32）は ok
    def test_ok(self):
        self.assertEqual(neo_chat_keyboard_shortcut_check("a"), {"ok": True, "problems": []})
        self.assertEqual(neo_chat_keyboard_shortcut_check("a" * 32), {"ok": True, "problems": []})

    # 試験: 空と 33 文字以上は problems に入る
    def test_problems(self):
        self.assertFalse(neo_chat_keyboard_shortcut_check("")["ok"])
        result = neo_chat_keyboard_shortcut_check("a" * 33)
        self.assertFalse(result["ok"])
        self.assertEqual(len(result["problems"]), 1)

    # 試験: 非 str は TypeError
    def test_type_error(self):
        for bad in (None, 1, b"ctrl", ["ctrl"]):
            with self.assertRaises(TypeError):
                neo_chat_keyboard_shortcut_check(bad)


if __name__ == "__main__":
    unittest.main()
