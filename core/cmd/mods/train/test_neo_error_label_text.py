import unittest

from neo_error_label_text import neo_error_label_text


class NeoErrorLabelTextTest(unittest.TestCase):
    # 正常系: 各エラー種別が日本語ラベルになることを確認する

    def test_maps_each_kind_to_label(self):
        self.assertEqual(neo_error_label_text("not_found"), "見つからない")
        self.assertEqual(neo_error_label_text("permission"), "権限がない")
        self.assertEqual(neo_error_label_text("network"), "通信できない")
        self.assertEqual(neo_error_label_text("memory"), "メモリ不足")

    # 拒否系: 表に無い種別と型違いを確認する

    def test_rejects_unknown_kind(self):
        with self.assertRaises(ValueError):
            neo_error_label_text("timeout")
        with self.assertRaises(ValueError):
            neo_error_label_text("")

    def test_rejects_non_string(self):
        with self.assertRaises(TypeError):
            neo_error_label_text(None)


if __name__ == "__main__":
    unittest.main()
