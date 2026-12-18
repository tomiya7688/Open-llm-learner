# 判断: 純粋関数。副作用なし。
import unittest

from neo_settings_reset_text import neo_settings_reset_text


class TestNeoSettingsResetText(unittest.TestCase):
    # 正常系: 名前を初期値に戻したという文になる
    def test_normal(self):
        self.assertEqual(neo_settings_reset_text("配色"), "配色を初期値に戻した")

    # 境界: 前後の空白は除かれる
    def test_trims_spaces(self):
        self.assertEqual(neo_settings_reset_text("  文字の大きさ  "), "文字の大きさを初期値に戻した")

    # 境界: 1 文字の名前でも文になる
    def test_single_char(self):
        self.assertEqual(neo_settings_reset_text("a"), "aを初期値に戻した")

    # 境界: 空や空白だけの名前は ValueError
    def test_empty_raises_value_error(self):
        with self.assertRaises(ValueError):
            neo_settings_reset_text("")
        with self.assertRaises(ValueError):
            neo_settings_reset_text("   ")

    # 型エラー: str 以外は TypeError
    def test_type_error(self):
        for bad in (None, 1, ["配色"], b"theme"):
            with self.assertRaises(TypeError):
                neo_settings_reset_text(bad)


if __name__ == "__main__":
    unittest.main()
