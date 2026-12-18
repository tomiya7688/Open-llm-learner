import unittest

from neo_notice_level_label import neo_notice_level_label


class NeoNoticeLevelLabelTest(unittest.TestCase):
    # 正常系: 3 種の重要さを日本語の表示名にする

    def test_maps_each_level(self):
        self.assertEqual(neo_notice_level_label("info"), "情報")
        self.assertEqual(neo_notice_level_label("warn"), "注意")
        self.assertEqual(neo_notice_level_label("error"), "エラー")

    # 境界: 大文字や前後の空白は別の値として拒否する

    def test_case_and_space_are_not_normalized(self):
        with self.assertRaises(ValueError):
            neo_notice_level_label("INFO")
        with self.assertRaises(ValueError):
            neo_notice_level_label(" info")
        with self.assertRaises(ValueError):
            neo_notice_level_label("")

    # 拒否系: 未知の重要さは ValueError、型違い（bool を含む）は TypeError

    def test_rejects_unknown_level(self):
        with self.assertRaises(ValueError):
            neo_notice_level_label("debug")

    def test_rejects_bool_and_wrong_types(self):
        with self.assertRaises(TypeError):
            neo_notice_level_label(True)
        with self.assertRaises(TypeError):
            neo_notice_level_label(None)
        with self.assertRaises(TypeError):
            neo_notice_level_label(1)


if __name__ == "__main__":
    unittest.main()
