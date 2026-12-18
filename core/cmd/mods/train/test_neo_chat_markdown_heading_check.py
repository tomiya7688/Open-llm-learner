import unittest

from neo_chat_markdown_heading_check import neo_chat_markdown_heading_check


class TestNeoChatMarkdownHeadingCheck(unittest.TestCase):
    # 正常系: 1〜6 の段は ok になる
    def test_valid_levels_are_ok(self):
        for level in range(1, 7):
            self.assertEqual(
                neo_chat_markdown_heading_check(level),
                {"ok": True, "problems": []},
            )

    # 境界: 0 と 7 は範囲外として problems に理由が入る
    def test_boundary_outside_range(self):
        for level in (0, 7):
            result = neo_chat_markdown_heading_check(level)
            self.assertFalse(result["ok"])
            self.assertEqual(result["problems"], ["見出しの段が範囲外"])

    # 境界: 負の値も範囲外になる
    def test_negative_is_outside(self):
        result = neo_chat_markdown_heading_check(-1)
        self.assertFalse(result["ok"])

    # 型エラー: float・str・None・bool は TypeError
    def test_type_errors(self):
        for value in (1.0, "1", None, True, False):
            with self.assertRaises(TypeError):
                neo_chat_markdown_heading_check(value)


if __name__ == "__main__":
    unittest.main()
