import unittest

from neo_notify_level_label import neo_notify_level_label


class NeoNotifyLevelLabelTest(unittest.TestCase):
    # 正常系: 3 つの段階を日本語の表示名にする

    def test_maps_each_level(self):
        self.assertEqual(neo_notify_level_label("info"), "情報")
        self.assertEqual(neo_notify_level_label("warn"), "注意")
        self.assertEqual(neo_notify_level_label("error"), "失敗")

    # 拒否系: 表に無い段階は ValueError、型違いは TypeError にする

    def test_rejects_unknown_level(self):
        for level in ("debug", "", "INFO"):
            with self.subTest(level=level):
                with self.assertRaises(ValueError):
                    neo_notify_level_label(level)

    def test_rejects_non_str(self):
        with self.assertRaises(TypeError):
            neo_notify_level_label(None)
        with self.assertRaises(TypeError):
            neo_notify_level_label(1)


if __name__ == "__main__":
    unittest.main()
