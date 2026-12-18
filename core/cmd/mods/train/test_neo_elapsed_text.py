import unittest

from neo_elapsed_text import neo_elapsed_text


class NeoElapsedTextTest(unittest.TestCase):
    # 正常系: 0 秒と各桁の整形を確認する

    def test_zero_seconds(self):
        self.assertEqual(neo_elapsed_text(0), "00:00:00")

    def test_formats_hours_minutes_seconds(self):
        self.assertEqual(neo_elapsed_text(59), "00:00:59")
        self.assertEqual(neo_elapsed_text(3725), "01:02:05")

    def test_hours_keep_two_digits_and_grow_beyond(self):
        self.assertEqual(neo_elapsed_text(100 * 3600), "100:00:00")

    # 拒否系: 負の値と型違いを確認する

    def test_rejects_negative(self):
        with self.assertRaises(ValueError):
            neo_elapsed_text(-1)

    def test_rejects_bool_and_wrong_types(self):
        with self.assertRaises(TypeError):
            neo_elapsed_text(True)
        with self.assertRaises(TypeError):
            neo_elapsed_text(1.0)


if __name__ == "__main__":
    unittest.main()
