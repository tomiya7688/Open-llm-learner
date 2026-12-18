import unittest

from neo_fan_label import neo_fan_label


class NeoFanLabelTest(unittest.TestCase):
    # 正常系: 3 つの指定がそれぞれ日本語になることを確認する

    def test_maps_each_mode_to_label(self):
        self.assertEqual(neo_fan_label("auto"), "自動")
        self.assertEqual(neo_fan_label("max"), "最大")
        self.assertEqual(neo_fan_label("quiet"), "静音")

    # 拒否系: 未知の文字列と型違いを確認する

    def test_rejects_unknown_string(self):
        with self.assertRaises(ValueError):
            neo_fan_label("turbo")
        with self.assertRaises(ValueError):
            neo_fan_label("")

    def test_rejects_non_string(self):
        with self.assertRaises(TypeError):
            neo_fan_label(1)
        with self.assertRaises(TypeError):
            neo_fan_label(None)


if __name__ == "__main__":
    unittest.main()
