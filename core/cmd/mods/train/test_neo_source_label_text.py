import unittest

from neo_source_label_text import neo_source_label_text


class NeoSourceLabelTextTest(unittest.TestCase):
    # 正常系: 三つの種類をそれぞれの表示名にする

    def test_maps_each_kind_to_label(self):
        self.assertEqual(neo_source_label_text("local"), "この端末")
        self.assertEqual(neo_source_label_text("hub"), "公開の取得先")
        self.assertEqual(neo_source_label_text("upload"), "アップロード")

    # 拒否系: 表に無い種類と型違いを確認する

    def test_rejects_unknown_kind(self):
        with self.assertRaises(ValueError):
            neo_source_label_text("remote")
        with self.assertRaises(ValueError):
            neo_source_label_text("LOCAL")
        with self.assertRaises(ValueError):
            neo_source_label_text("")

    def test_rejects_non_str(self):
        with self.assertRaises(TypeError):
            neo_source_label_text(None)
        with self.assertRaises(TypeError):
            neo_source_label_text(1)


if __name__ == "__main__":
    unittest.main()
