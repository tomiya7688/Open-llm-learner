import unittest

from neo_idle_detect_check import neo_idle_detect_check


class NeoIdleDetectCheckTest(unittest.TestCase):
    # 正常系: 閾値との比較で空き時間と操作中が分かれることを確認する

    def test_idle_when_at_or_above_threshold(self):
        self.assertEqual(neo_idle_detect_check(300, 300), "空き時間")
        self.assertEqual(neo_idle_detect_check(301, 300), "空き時間")

    def test_active_when_below_threshold(self):
        self.assertEqual(neo_idle_detect_check(299, 300), "操作中")
        self.assertEqual(neo_idle_detect_check(0, 1), "操作中")

    # 拒否系: 範囲外と型違いを確認する

    def test_rejects_negative_elapsed_or_small_threshold(self):
        with self.assertRaises(ValueError):
            neo_idle_detect_check(-1, 300)
        with self.assertRaises(ValueError):
            neo_idle_detect_check(10, 0)

    def test_rejects_bool_float_and_wrong_types(self):
        with self.assertRaises(TypeError):
            neo_idle_detect_check(True, 300)
        with self.assertRaises(TypeError):
            neo_idle_detect_check(10.0, 300)
        with self.assertRaises(TypeError):
            neo_idle_detect_check(10, "300")


if __name__ == "__main__":
    unittest.main()
