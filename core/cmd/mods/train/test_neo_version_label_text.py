import unittest

from neo_version_label_text import neo_version_label_text


class NeoVersionLabelTextTest(unittest.TestCase):
    # 正常系: 版と段階を一行にする

    def test_builds_version_label(self):
        self.assertEqual(neo_version_label_text(3, "試験"), "v3 試験")

    def test_accepts_version_one(self):
        self.assertEqual(neo_version_label_text(1, "初版"), "v1 初版")

    # 拒否系: 範囲外と型違い（bool を含む）を確認する

    def test_rejects_version_below_one(self):
        with self.assertRaises(ValueError):
            neo_version_label_text(0, "試験")
        with self.assertRaises(ValueError):
            neo_version_label_text(-2, "試験")

    def test_rejects_empty_stage(self):
        with self.assertRaises(ValueError):
            neo_version_label_text(3, "")
        with self.assertRaises(ValueError):
            neo_version_label_text(3, "  ")

    def test_rejects_bool_and_wrong_types(self):
        with self.assertRaises(TypeError):
            neo_version_label_text(True, "試験")
        with self.assertRaises(TypeError):
            neo_version_label_text(1.0, "試験")
        with self.assertRaises(TypeError):
            neo_version_label_text(3, None)


if __name__ == "__main__":
    unittest.main()
