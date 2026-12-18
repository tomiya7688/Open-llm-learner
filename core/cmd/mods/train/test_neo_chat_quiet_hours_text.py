# 判断: 純粋関数の試験。副作用なし。
import unittest

from neo_chat_quiet_hours_text import neo_chat_quiet_hours_text


class NeoChatQuietHoursTextTest(unittest.TestCase):
    # 試験: 2 桁に揃えた「HH時〜HH時」になる
    def test_text(self):
        self.assertEqual(neo_chat_quiet_hours_text(22, 7), "22時〜07時")
        self.assertEqual(neo_chat_quiet_hours_text(0, 23), "00時〜23時")

    # 試験: bool と非 int は TypeError
    def test_type_error(self):
        for bad in (True, 1.0, "1", None):
            with self.assertRaises(TypeError):
                neo_chat_quiet_hours_text(bad, 3)

    # 試験: 範囲外は ValueError
    def test_value_error(self):
        for bad in (-1, 24):
            with self.assertRaises(ValueError):
                neo_chat_quiet_hours_text(bad, 3)
            with self.assertRaises(ValueError):
                neo_chat_quiet_hours_text(3, bad)


if __name__ == "__main__":
    unittest.main()
