import unittest

from neo_button_label_text import neo_button_label_text


class NeoButtonLabelTextTest(unittest.TestCase):
    # 正常系: 各操作が日本語ラベルになることを確認する

    def test_maps_each_action_to_label(self):
        self.assertEqual(neo_button_label_text("save"), "保存")
        self.assertEqual(neo_button_label_text("cancel"), "取消")
        self.assertEqual(neo_button_label_text("run"), "実行")
        self.assertEqual(neo_button_label_text("stop"), "停止")

    # 拒否系: 表に無い操作と型違いを確認する

    def test_rejects_unknown_action(self):
        with self.assertRaises(ValueError):
            neo_button_label_text("delete")
        with self.assertRaises(ValueError):
            neo_button_label_text("SAVE")

    def test_rejects_non_string(self):
        with self.assertRaises(TypeError):
            neo_button_label_text(None)


if __name__ == "__main__":
    unittest.main()
