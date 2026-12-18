# 判断: 純粋関数の試験。副作用なし。
import unittest

from neo_chat_language_code_check import neo_chat_language_code_check


class NeoChatLanguageCodeCheckTest(unittest.TestCase):
    # 試験: 許可された 7 言語はすべて ok
    def test_ok(self):
        for code in ("ja", "en", "zh", "ko", "fr", "de", "es"):
            self.assertEqual(neo_chat_language_code_check(code), {"ok": True, "problems": []})

    # 試験: 許可されない言語は problems に入る
    def test_not_allowed(self):
        for code in ("it", "JA", ""):
            result = neo_chat_language_code_check(code)
            self.assertFalse(result["ok"])
            self.assertEqual(len(result["problems"]), 1)

    # 試験: 非 str は TypeError
    def test_type_error(self):
        for bad in (None, 1, b"ja", ["ja"]):
            with self.assertRaises(TypeError):
                neo_chat_language_code_check(bad)


if __name__ == "__main__":
    unittest.main()
