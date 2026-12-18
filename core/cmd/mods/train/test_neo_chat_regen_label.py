# 判断: 純粋関数。副作用なし。
import unittest

from neo_chat_regen_label import neo_chat_regen_label


class NeoChatRegenLabelTest(unittest.TestCase):
    # 正常系: 3 方式がそれぞれの表示名になる
    def test_known_modes(self):
        self.assertEqual(neo_chat_regen_label("same"), "同じ条件で")
        self.assertEqual(neo_chat_regen_label("vary"), "少し変えて")
        self.assertEqual(neo_chat_regen_label("longer"), "長めに")

    # 値エラー: 対応外の方式は ValueError
    def test_unknown_mode_raises_value_error(self):
        with self.assertRaises(ValueError):
            neo_chat_regen_label("shorter")

    # 境界: 大文字は表の文言と違うため ValueError
    def test_uppercase_raises_value_error(self):
        with self.assertRaises(ValueError):
            neo_chat_regen_label("SAME")

    # 境界: 空文字は ValueError
    def test_empty_string_raises_value_error(self):
        with self.assertRaises(ValueError):
            neo_chat_regen_label("")

    # 型エラー: str 以外なら TypeError
    def test_non_str_raises_type_error(self):
        with self.assertRaises(TypeError):
            neo_chat_regen_label(0)

    # 型エラー: None なら TypeError
    def test_none_raises_type_error(self):
        with self.assertRaises(TypeError):
            neo_chat_regen_label(None)


if __name__ == "__main__":
    unittest.main()
