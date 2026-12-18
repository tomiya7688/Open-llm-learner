# 判断: 純粋関数。副作用なし。
import unittest

from neo_theme_mode_label import neo_theme_mode_label


class TestNeoThemeModeLabel(unittest.TestCase):
    # 正常系: 3 つの配色がそれぞれの表示名になる
    def test_normal(self):
        self.assertEqual(neo_theme_mode_label("light"), "明るい")
        self.assertEqual(neo_theme_mode_label("dark"), "暗い")
        self.assertEqual(neo_theme_mode_label("system"), "システムに合わせる")

    # 境界: 大文字や前後の空白は別の値として ValueError
    def test_case_and_space_raise(self):
        for bad in ("Light", "dark ", ""):
            with self.assertRaises(ValueError):
                neo_theme_mode_label(bad)

    # 異常系: 対応表に無い値は ValueError
    def test_unknown_raises_value_error(self):
        with self.assertRaises(ValueError):
            neo_theme_mode_label("blue")

    # 型エラー: str 以外は TypeError
    def test_type_error(self):
        for bad in (None, 1, b"dark", ["light"]):
            with self.assertRaises(TypeError):
                neo_theme_mode_label(bad)


if __name__ == "__main__":
    unittest.main()
