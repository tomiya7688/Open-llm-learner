import unittest

from neo_export_done_text import neo_export_done_text


class NeoExportDoneTextTest(unittest.TestCase):
    # 正常系: 表示文の形を確認する

    def test_builds_done_text(self):
        self.assertEqual(neo_export_done_text("model.gguf"), "書き出し完了: model.gguf")

    # 拒否系: 不正な名前と型違いを確認する

    def test_rejects_empty_or_slash_name(self):
        with self.assertRaises(ValueError):
            neo_export_done_text("")
        with self.assertRaises(ValueError):
            neo_export_done_text("a/b")

    def test_rejects_wrong_type(self):
        with self.assertRaises(TypeError):
            neo_export_done_text(None)
        with self.assertRaises(TypeError):
            neo_export_done_text(1)


if __name__ == "__main__":
    unittest.main()
