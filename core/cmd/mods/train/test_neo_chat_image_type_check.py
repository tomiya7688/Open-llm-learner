# 判断: 純粋関数。副作用なし。
import unittest

from neo_chat_image_type_check import neo_chat_image_type_check


class NeoChatImageTypeCheckTest(unittest.TestCase):
    # 正常系: 対応する 4 種類はいずれも ok
    def test_supported_types_are_ok(self):
        for kind in ("png", "jpg", "webp", "gif"):
            with self.subTest(kind=kind):
                self.assertEqual(neo_chat_image_type_check(kind), {"ok": True, "problems": []})

    # 異常系: 対応外の種類は問題になる
    def test_unsupported_type_reports_problem(self):
        result = neo_chat_image_type_check("bmp")
        self.assertFalse(result["ok"])
        self.assertEqual(result["problems"], ["画像の種類が未対応"])

    # 境界: 大文字は表の文言と違うため未対応
    def test_uppercase_is_unsupported(self):
        self.assertFalse(neo_chat_image_type_check("PNG")["ok"])

    # 境界: 空文字は未対応
    def test_empty_string_is_unsupported(self):
        self.assertFalse(neo_chat_image_type_check("")["ok"])

    # 型エラー: str 以外なら TypeError
    def test_non_str_raises_type_error(self):
        with self.assertRaises(TypeError):
            neo_chat_image_type_check(1)

    # 型エラー: None なら TypeError
    def test_none_raises_type_error(self):
        with self.assertRaises(TypeError):
            neo_chat_image_type_check(None)


if __name__ == "__main__":
    unittest.main()
