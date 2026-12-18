import unittest

from neo_throttle_level_label import neo_throttle_level_label


class NeoThrottleLevelLabelTest(unittest.TestCase):
    # 正常系: 三種類の絞り方の表示名を確認する

    def test_known_levels_map_to_labels(self):
        self.assertEqual(neo_throttle_level_label("none"), "絞らない")
        self.assertEqual(neo_throttle_level_label("light"), "軽く絞る")
        self.assertEqual(neo_throttle_level_label("heavy"), "強く絞る")

    # 拒否系: 未知の値と型違いを確認する

    def test_rejects_unknown_level(self):
        with self.assertRaises(ValueError):
            neo_throttle_level_label("medium")
        with self.assertRaises(ValueError):
            neo_throttle_level_label("")

    def test_rejects_non_string(self):
        with self.assertRaises(TypeError):
            neo_throttle_level_label(1)
        with self.assertRaises(TypeError):
            neo_throttle_level_label(None)


if __name__ == "__main__":
    unittest.main()
