import unittest

from neo_priority_label import neo_priority_label


class NeoPriorityLabelTest(unittest.TestCase):
    # 正常系: 3 種類の優先度が日本語の表示名になることを確認する

    def test_maps_each_priority(self):
        self.assertEqual(neo_priority_label("low"), "低い")
        self.assertEqual(neo_priority_label("normal"), "普通")
        self.assertEqual(neo_priority_label("high"), "高い")

    # 拒否系: 表に無い文字列は ValueError、型違いは TypeError になることを確認する

    def test_rejects_unknown_string(self):
        with self.assertRaises(ValueError):
            neo_priority_label("urgent")
        with self.assertRaises(ValueError):
            neo_priority_label("")
        with self.assertRaises(ValueError):
            neo_priority_label("LOW")

    def test_rejects_wrong_types(self):
        with self.assertRaises(TypeError):
            neo_priority_label(1)
        with self.assertRaises(TypeError):
            neo_priority_label(None)
        with self.assertRaises(TypeError):
            neo_priority_label(True)


if __name__ == "__main__":
    unittest.main()
