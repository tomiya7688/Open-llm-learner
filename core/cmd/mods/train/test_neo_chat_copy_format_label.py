# 判断: 純粋関数。副作用なし。
# neo_chat_copy_format_label の試験。外部への通信・I/O は行わない。
import unittest

from neo_chat_copy_format_label import copy_format_label


class CopyFormatLabelTest(unittest.TestCase):
    # 三つの形式がそれぞれ表示名に変わることを確かめる。
    def test_known_formats(self):
        self.assertEqual(copy_format_label("plain"), "プレーンテキスト")
        self.assertEqual(copy_format_label("markdown"), "Markdown")
        self.assertEqual(copy_format_label("code"), "コード")

    # 表に無い形式（大文字や他の値）は ValueError になることを確かめる。
    def test_unknown_format_raises_value_error(self):
        for value in ("PLAIN", "pdf", ""):
            with self.subTest(value=value):
                with self.assertRaises(ValueError):
                    copy_format_label(value)

    # str 以外（bool・None・int を含む）は TypeError になることを確かめる。
    def test_non_str_raises_type_error(self):
        for value in (None, 1, True, ["plain"]):
            with self.subTest(value=value):
                with self.assertRaises(TypeError):
                    copy_format_label(value)


if __name__ == "__main__":
    unittest.main()
