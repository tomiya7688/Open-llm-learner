import unittest

from neo_notice_text_u9058 import neo_notice_text_u9058


class NeoNoticeTextTest(unittest.TestCase):
    # 正常系: 重要さを角括弧で前に付ける

    def test_builds_bracketed_text(self):
        self.assertEqual(neo_notice_text_u9058("保存しました", "info"), "[info] 保存しました")

    # 境界: 3 種の重要さと 1 字の文を受け付ける

    def test_accepts_each_level_and_single_char(self):
        self.assertEqual(neo_notice_text_u9058("!", "warn"), "[warn] !")
        self.assertEqual(neo_notice_text_u9058("x", "error"), "[error] x")

    # 拒否系: 空の文、未知の重要さは ValueError

    def test_rejects_empty_text(self):
        with self.assertRaises(ValueError):
            neo_notice_text_u9058("", "info")
        with self.assertRaises(ValueError):
            neo_notice_text_u9058("   ", "info")

    def test_rejects_unknown_level(self):
        with self.assertRaises(ValueError):
            neo_notice_text_u9058("文", "debug")

    # 拒否系: 型違い（bool を含む）は TypeError

    def test_rejects_bool_and_wrong_types(self):
        with self.assertRaises(TypeError):
            neo_notice_text_u9058(True, "info")
        with self.assertRaises(TypeError):
            neo_notice_text_u9058("文", False)
        with self.assertRaises(TypeError):
            neo_notice_text_u9058(None, "info")


if __name__ == "__main__":
    unittest.main()
