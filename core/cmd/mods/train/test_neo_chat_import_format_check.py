# neo_chat_import_format_check（U9189）の試験。標準ライブラリの unittest だけを使う。
# {"責務":{"module":"取り込み形式の判定、扱えない形式の問題化、型の拒否を試験する"}}
import unittest

from neo_chat_import_format_check import chat_import_format_check


class ChatImportFormatCheckTest(unittest.TestCase):
    # {"責務":{"ChatImportFormatCheckTest":"chat_import_format_check の判定と拒否する入力を試験する"}}

    # 試験名: md・txt・json は ok になる
    def test_supported_formats_are_ok(self):
        for fmt in ("md", "txt", "json"):
            with self.subTest(fmt=fmt):
                self.assertEqual(chat_import_format_check(fmt), {"ok": True, "problems": []})

    # 試験名: 扱えない形式は問題「取り込めない形式」になる
    def test_unsupported_format_is_problem(self):
        result = chat_import_format_check("pdf")
        self.assertFalse(result["ok"])
        self.assertEqual(result["problems"], ["取り込めない形式"])

    # 試験名: 空文字や大文字は扱えない形式として問題になる
    def test_empty_and_uppercase_are_problems(self):
        self.assertFalse(chat_import_format_check("")["ok"])
        self.assertFalse(chat_import_format_check("JSON")["ok"])

    # 試験名: str 以外の値は型エラーになる
    def test_type_errors(self):
        with self.assertRaises(TypeError):
            chat_import_format_check(None)
        with self.assertRaises(TypeError):
            chat_import_format_check(["json"])


if __name__ == "__main__":
    unittest.main()
