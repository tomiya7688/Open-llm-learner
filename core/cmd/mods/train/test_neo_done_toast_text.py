import unittest

from neo_done_toast_text import neo_done_toast_text


class NeoDoneToastTextTest(unittest.TestCase):
    # 正常系: 作業名の後ろに完了の文言が付くことを確認する

    def test_appends_completion_phrase(self):
        self.assertEqual(neo_done_toast_text("学習"), "学習 が完了しました")

    # 拒否系: 空の作業名と型違いを確認する

    def test_rejects_empty_or_blank(self):
        with self.assertRaises(ValueError):
            neo_done_toast_text("")
        with self.assertRaises(ValueError):
            neo_done_toast_text("   ")

    def test_rejects_bool_and_wrong_types(self):
        with self.assertRaises(TypeError):
            neo_done_toast_text(True)
        with self.assertRaises(TypeError):
            neo_done_toast_text(1)
