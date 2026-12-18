import unittest

from neo_yield_seconds_text import neo_yield_seconds_text


class NeoYieldSecondsTextTest(unittest.TestCase):
    # 正常系: 0 と正の秒数の表示を確認する

    def test_zero_means_no_yield(self):
        self.assertEqual(neo_yield_seconds_text(0), "譲らない")

    def test_positive_seconds_are_shown(self):
        self.assertEqual(neo_yield_seconds_text(5), "5 秒だけ譲る")

    # 拒否系: 範囲外と型違いを確認する

    def test_rejects_negative(self):
        with self.assertRaises(ValueError):
            neo_yield_seconds_text(-1)

    def test_rejects_bool_and_wrong_types(self):
        with self.assertRaises(TypeError):
            neo_yield_seconds_text(True)
        with self.assertRaises(TypeError):
            neo_yield_seconds_text(1.0)


if __name__ == "__main__":
    unittest.main()
