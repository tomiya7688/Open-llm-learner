# neo_chat_export_name_check（U9240）の試験。標準ライブラリの unittest だけを使う。
# {"責務":{"module":"書き出しの名前の空と禁止文字の確認、型違いの拒否を試験する"}}
import unittest

from neo_chat_export_name_check import neo_chat_export_name_check


class NeoChatExportNameCheckTest(unittest.TestCase):
    # {"責務":{"NeoChatExportNameCheckTest":"書き出しの名前の判定結果と拒否する入力を試験する"}}

    # 試験名: 空でなく禁止文字を含まない名前は ok になる
    def test_valid_name_is_ok(self):
        self.assertEqual(neo_chat_export_name_check("チャット 2026"), {"ok": True, "problems": []})

    # 試験名: 禁止文字（/ \ : * ? " < > |）はすべて problems に入る
    def test_forbidden_chars_add_problem(self):
        for char in '/\\:*?"<>|':
            with self.subTest(char=char):
                result = neo_chat_export_name_check("a" + char + "b")
                self.assertFalse(result["ok"])
                self.assertEqual(len(result["problems"]), 1)
                self.assertIn(char, result["problems"][0])

    # 試験名: 空（空白だけを含む）の名前は problems に入る
    def test_empty_name_adds_problem(self):
        for name in ("", "   "):
            with self.subTest(name=name):
                result = neo_chat_export_name_check(name)
                self.assertFalse(result["ok"])

    # 試験名: 文字列でない時は TypeError
    def test_wrong_type_raises_type_error(self):
        with self.assertRaises(TypeError):
            neo_chat_export_name_check(None)
        with self.assertRaises(TypeError):
            neo_chat_export_name_check(123)


if __name__ == "__main__":
    unittest.main()
