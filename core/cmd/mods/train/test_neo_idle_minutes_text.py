import unittest

from neo_idle_minutes_text import neo_idle_minutes_text


class NeoIdleMinutesTextTest(unittest.TestCase):
    # 正常系: 0 分を含む分数の表示を確認する

    def test_formats_minutes(self):
        self.assertEqual(neo_idle_minutes_text(15), "15 分間の空き")

    def test_zero_is_valid(self):
        self.assertEqual(neo_idle_minutes_text(0), "0 分間の空き")

    # 拒否系: 範囲外と型違いを確認する

    def test_rejects_negative(self):
        with self.assertRaises(ValueError):
            neo_idle_minutes_text(-1)

    def test_rejects_bool_and_wrong_types(self):
        with self.assertRaises(TypeError):
            neo_idle_minutes_text(True)
        with self.assertRaises(TypeError):
            neo_idle_minutes_text(5.0)


if __name__ == "__main__":
    unittest.main()
