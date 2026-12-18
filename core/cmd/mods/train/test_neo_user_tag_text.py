import unittest

from neo_user_tag_text import neo_user_tag_text


class NeoUserTagTextTest(unittest.TestCase):
    # 正常系: 前後の空白を除いて「利用者: 名前」の形にする

    def test_formats_name(self):
        self.assertEqual(neo_user_tag_text("たろう"), "利用者: たろう")

    def test_trims_surrounding_spaces(self):
        self.assertEqual(neo_user_tag_text("  Alice  "), "利用者: Alice")

    # 拒否系: 空（空白だけを含む）は ValueError、型違いは TypeError

    def test_rejects_empty_or_blank(self):
        with self.assertRaises(ValueError):
            neo_user_tag_text("")
        with self.assertRaises(ValueError):
            neo_user_tag_text("   ")

    def test_rejects_wrong_type(self):
        with self.assertRaises(TypeError):
            neo_user_tag_text(None)
        with self.assertRaises(TypeError):
            neo_user_tag_text(1)


if __name__ == "__main__":
    unittest.main()
