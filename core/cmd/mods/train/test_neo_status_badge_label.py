import unittest

from neo_status_badge_label import neo_status_badge_label


class NeoStatusBadgeLabelTest(unittest.TestCase):
    # 正常系: 5 種類の状態のラベルを確認する

    def test_maps_each_state_to_label(self):
        self.assertEqual(neo_status_badge_label("idle"), "待機")
        self.assertEqual(neo_status_badge_label("running"), "学習中")
        self.assertEqual(neo_status_badge_label("paused"), "一時停止")
        self.assertEqual(neo_status_badge_label("done"), "完了")
        self.assertEqual(neo_status_badge_label("failed"), "失敗")

    # 拒否系: 未知の状態と型違いを確認する

    def test_rejects_unknown_state(self):
        with self.assertRaises(ValueError):
            neo_status_badge_label("stopped")
        with self.assertRaises(ValueError):
            neo_status_badge_label("")

    def test_rejects_non_string(self):
        with self.assertRaises(TypeError):
            neo_status_badge_label(None)
        with self.assertRaises(TypeError):
            neo_status_badge_label(1)


if __name__ == "__main__":
    unittest.main()
