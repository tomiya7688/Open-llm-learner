import unittest

from neo_elapsed_text_u9056 import neo_elapsed_text_u9056


class NeoElapsedTextTest(unittest.TestCase):
    # 正常系: 秒を HH:MM:SS にする

    def test_formats_hours_minutes_seconds(self):
        self.assertEqual(neo_elapsed_text_u9056(3725), "01:02:05")

    # 範囲境界: 0 秒、60 秒の繰り上がり、100 時間以上

    def test_boundaries(self):
        self.assertEqual(neo_elapsed_text_u9056(0), "00:00:00")
        self.assertEqual(neo_elapsed_text_u9056(59), "00:00:59")
        self.assertEqual(neo_elapsed_text_u9056(60), "00:01:00")
        self.assertEqual(neo_elapsed_text_u9056(3600), "01:00:00")
        self.assertEqual(neo_elapsed_text_u9056(360000), "100:00:00")

    # 拒否系: 負の値は ValueError、型違い（bool を含む）は TypeError

    def test_rejects_negative_with_value_error(self):
        with self.assertRaises(ValueError):
            neo_elapsed_text_u9056(-1)

    def test_rejects_bool_and_wrong_types(self):
        with self.assertRaises(TypeError):
            neo_elapsed_text_u9056(True)
        with self.assertRaises(TypeError):
            neo_elapsed_text_u9056(1.5)
        with self.assertRaises(TypeError):
            neo_elapsed_text_u9056("60")


if __name__ == "__main__":
    unittest.main()
