# neo_chat_code_block_lang_check（U9278）の試験。標準ライブラリの unittest だけを使う。
# {"責務":"コードブロックの言語名の検査（空・長さ・文字種・型）を試験する"}
import unittest

from neo_chat_code_block_lang_check import neo_chat_code_block_lang_check


class NeoChatCodeBlockLangCheckTest(unittest.TestCase):
    # {"責務":"NeoChatCodeBlockLangCheckTest":"言語名の検査結果と拒否する入力を試験する"}

    # 試験名: 英数字・+・#・-・_ だけの名前は ok になる
    def test_allowed_names_are_ok(self):
        for lang in ("python", "C++", "c#", "objective-c", "py_3"):
            with self.subTest(lang=lang):
                self.assertEqual(neo_chat_code_block_lang_check(lang), {"ok": True, "problems": []})

    # 試験名: 空文字は problems に入る
    def test_empty_is_problem(self):
        result = neo_chat_code_block_lang_check("")
        self.assertFalse(result["ok"])
        self.assertEqual(len(result["problems"]), 1)

    # 試験名: 32 文字は ok、33 文字は problems に入る
    def test_length_limit(self):
        self.assertTrue(neo_chat_code_block_lang_check("a" * 32)["ok"])
        self.assertFalse(neo_chat_code_block_lang_check("a" * 33)["ok"])

    # 試験名: 使えない文字（空白・記号・全角）は problems に入る
    def test_disallowed_characters_are_problem(self):
        for lang in ("py thon", "c.s", "rb!", "ｐｙ"):
            with self.subTest(lang=lang):
                self.assertFalse(neo_chat_code_block_lang_check(lang)["ok"])

    # 試験名: str 以外は TypeError
    def test_non_str_raises_type_error(self):
        with self.assertRaises(TypeError):
            neo_chat_code_block_lang_check(None)


if __name__ == "__main__":
    unittest.main()
