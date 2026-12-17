import unittest

from neo_help_topic_check import neo_help_topic_check


class HelpTopicCheckTest(unittest.TestCase):
    # 正常系: 1 文字以上 40 文字以下で改行なしは ok になることを確認する

    def test_one_char_is_ok(self):
        self.assertEqual(neo_help_topic_check("a"), {"ok": True, "problems": []})

    def test_forty_chars_is_ok(self):
        self.assertTrue(neo_help_topic_check("a" * 40)["ok"])

    def test_japanese_is_ok(self):
        self.assertTrue(neo_help_topic_check("学習の始め方")["ok"])

    def test_typical_title_is_ok(self):
        self.assertTrue(neo_help_topic_check("チェックポイントの使い方")["ok"])

    def test_space_inside_is_ok(self):
        self.assertTrue(neo_help_topic_check("GPU の設定")["ok"])

    def test_problems_empty_when_ok(self):
        self.assertEqual(neo_help_topic_check("設定")["problems"], [])

    def test_thirty_nine_chars_is_ok(self):
        self.assertTrue(neo_help_topic_check("b" * 39)["ok"])

    def test_symbols_are_ok(self):
        self.assertTrue(neo_help_topic_check("Q&A / FAQ")["ok"])

    # 異常系: 空・長すぎ・改行・型違いを確認する

    def test_empty_is_not_ok(self):
        self.assertEqual(
            neo_help_topic_check(""), {"ok": False, "problems": ["項目名が不正"]}
        )

    def test_forty_one_chars_is_not_ok(self):
        self.assertFalse(neo_help_topic_check("a" * 41)["ok"])

    def test_newline_is_not_ok(self):
        self.assertFalse(neo_help_topic_check("設定\n説明")["ok"])

    def test_carriage_return_is_not_ok(self):
        self.assertFalse(neo_help_topic_check("設定\r")["ok"])

    def test_trailing_newline_is_not_ok(self):
        self.assertFalse(neo_help_topic_check("設定\n")["ok"])

    def test_long_japanese_is_not_ok(self):
        self.assertFalse(neo_help_topic_check("あ" * 41)["ok"])

    def test_int_raises_type_error(self):
        with self.assertRaises(TypeError):
            neo_help_topic_check(1)

    def test_none_raises_type_error(self):
        with self.assertRaises(TypeError):
            neo_help_topic_check(None)

    def test_bytes_raises_type_error(self):
        with self.assertRaises(TypeError):
            neo_help_topic_check(b"help")


if __name__ == "__main__":
    unittest.main()
