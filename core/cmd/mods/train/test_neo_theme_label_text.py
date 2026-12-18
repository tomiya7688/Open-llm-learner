import json
import unittest

from neo_theme_label_text import neo_theme_label_text


class TestNeoThemeLabelText(unittest.TestCase):
    # 正常系

    def test_ok_lightは明るいになる(self):
        self.assertEqual(neo_theme_label_text("light"), "明るい")

    def test_ok_darkは暗いになる(self):
        self.assertEqual(neo_theme_label_text("dark"), "暗い")

    def test_ok_systemはシステム設定になる(self):
        self.assertEqual(neo_theme_label_text("system"), "システム設定")

    def test_ok_結果は文字列になる(self):
        self.assertIsInstance(neo_theme_label_text("light"), str)

    def test_ok_同じ入力は同じ結果になる(self):
        self.assertEqual(neo_theme_label_text("dark"), neo_theme_label_text("dark"))

    def test_ok_結果はjsonで表せる(self):
        label = neo_theme_label_text("system")
        self.assertEqual(json.loads(json.dumps(label)), label)

    def test_ok_三つのテーマは別々の表示名になる(self):
        labels = {neo_theme_label_text(t) for t in ("light", "dark", "system")}
        self.assertEqual(len(labels), 3)

    def test_ok_表示名は空でない(self):
        self.assertTrue(neo_theme_label_text("light"))

    # 異常系

    def test_err_未知のテーマは値エラーになる(self):
        with self.assertRaises(ValueError):
            neo_theme_label_text("sepia")

    def test_err_空文字は値エラーになる(self):
        with self.assertRaises(ValueError):
            neo_theme_label_text("")

    def test_err_大文字のLightは値エラーになる(self):
        with self.assertRaises(ValueError):
            neo_theme_label_text("Light")

    def test_err_前後に空白があると値エラーになる(self):
        with self.assertRaises(ValueError):
            neo_theme_label_text(" dark ")

    def test_err_Noneは型エラーになる(self):
        with self.assertRaises(TypeError):
            neo_theme_label_text(None)

    def test_err_整数は型エラーになる(self):
        with self.assertRaises(TypeError):
            neo_theme_label_text(0)

    def test_err_リストは型エラーになる(self):
        with self.assertRaises(TypeError):
            neo_theme_label_text(["light"])

    def test_err_バイト列は型エラーになる(self):
        with self.assertRaises(TypeError):
            neo_theme_label_text(b"dark")


if __name__ == "__main__":
    unittest.main()
