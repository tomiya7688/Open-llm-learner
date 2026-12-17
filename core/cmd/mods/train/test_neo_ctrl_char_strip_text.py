import unittest

from neo_ctrl_char_strip_text import ctrl_char_strip_text


class CtrlCharStripTextTest(unittest.TestCase):
    # 正常系: 制御文字の除去と、残す文字の確認

    def test_removes_control_chars_and_del(self):
        self.assertEqual(ctrl_char_strip_text("a\x01b\x1fc\x7fd"), "abcd")

    def test_keeps_newline_and_tab(self):
        self.assertEqual(ctrl_char_strip_text("1\n2\t3"), "1\n2\t3")

    def test_keeps_normal_japanese_text(self):
        self.assertEqual(ctrl_char_strip_text("猫が好き 🐱"), "猫が好き 🐱")

    def test_empty_string_returns_empty(self):
        self.assertEqual(ctrl_char_strip_text(""), "")

    # 境界値: 32 と 127 の前後で判定が変わることを確認する

    def test_boundary_at_32_and_127(self):
        # 31 は除去、32（空白）と 126（~）は残す
        self.assertEqual(ctrl_char_strip_text(chr(31) + chr(32) + chr(126)), " ~")
        # 127 は除去、128 は制御文字として扱わない
        self.assertEqual(ctrl_char_strip_text(chr(127) + chr(128)), chr(128))

    def test_nul_is_removed(self):
        self.assertEqual(ctrl_char_strip_text("\x00x\x00"), "x")

    def test_only_controls_returns_empty(self):
        self.assertEqual(ctrl_char_strip_text("\x01\x02\x7f"), "")

    # 型違い: str 以外は TypeError にする

    def test_non_str_raises_type_error(self):
        with self.assertRaises(TypeError):
            ctrl_char_strip_text(b"abc")
        with self.assertRaises(TypeError):
            ctrl_char_strip_text(None)


if __name__ == "__main__":
    unittest.main()
