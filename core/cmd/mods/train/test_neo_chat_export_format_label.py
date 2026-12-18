# neo_chat_export_format_label（U9188）の試験。標準ライブラリの unittest だけを使う。
# {"責務":{"module":"書き出し形式の表示名への変換、対応外の形式と型の拒否を試験する"}}
import unittest

from neo_chat_export_format_label import chat_export_format_label


class ChatExportFormatLabelTest(unittest.TestCase):
    # {"責務":{"ChatExportFormatLabelTest":"chat_export_format_label の変換と拒否する入力を試験する"}}

    # 試験名: md・txt・json を表示名に変換する
    def test_known_formats(self):
        self.assertEqual(chat_export_format_label("md"), "Markdown")
        self.assertEqual(chat_export_format_label("txt"), "テキスト")
        self.assertEqual(chat_export_format_label("json"), "JSON")

    # 試験名: 大文字や余分な空白は対応外として拒否する
    def test_unknown_formats_rejected(self):
        with self.assertRaises(ValueError):
            chat_export_format_label("MD")
        with self.assertRaises(ValueError):
            chat_export_format_label(" md")
        with self.assertRaises(ValueError):
            chat_export_format_label("pdf")

    # 試験名: str 以外の値は型エラーになる
    def test_type_errors(self):
        with self.assertRaises(TypeError):
            chat_export_format_label(None)
        with self.assertRaises(TypeError):
            chat_export_format_label(1)


if __name__ == "__main__":
    unittest.main()
