# 判断: 純粋関数の試験。副作用なし。
import unittest

from neo_chat_language_label import neo_chat_language_label


class NeoChatLanguageLabelTest(unittest.TestCase):
    # 試験: 各言語コードが表示名になる
    def test_label(self):
        self.assertEqual(neo_chat_language_label("ja"), "日本語")
        self.assertEqual(neo_chat_language_label("en"), "英語")
        self.assertEqual(neo_chat_language_label("zh"), "中国語")
        self.assertEqual(neo_chat_language_label("ko"), "韓国語")
        self.assertEqual(neo_chat_language_label("fr"), "フランス語")
        self.assertEqual(neo_chat_language_label("de"), "ドイツ語")
        self.assertEqual(neo_chat_language_label("es"), "スペイン語")

    # 試験: 対応のない言語コードは ValueError
    def test_value_error(self):
        for bad in ("it", "JA", ""):
            with self.assertRaises(ValueError):
                neo_chat_language_label(bad)

    # 試験: 非 str は TypeError
    def test_type_error(self):
        for bad in (None, 1, b"ja"):
            with self.assertRaises(TypeError):
                neo_chat_language_label(bad)


if __name__ == "__main__":
    unittest.main()
