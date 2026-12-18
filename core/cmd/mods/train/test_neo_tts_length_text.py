import unittest

from neo_tts_length_text import neo_tts_length_text


class NeoTtsLengthTextTest(unittest.TestCase):
    # 正常系: 0 は「0 秒」、それ以外は 6 文字あたり 1 秒を切り上げる

    def test_zero_is_zero_seconds(self):
        self.assertEqual(neo_tts_length_text(0), "0 秒")

    def test_rounds_up_by_six(self):
        self.assertEqual(neo_tts_length_text(1), "約 1 秒")
        self.assertEqual(neo_tts_length_text(6), "約 1 秒")
        self.assertEqual(neo_tts_length_text(7), "約 2 秒")
        self.assertEqual(neo_tts_length_text(12), "約 2 秒")

    # 拒否系: 負の値は ValueError、型違い（bool を含む）は TypeError にする

    def test_rejects_negative(self):
        with self.assertRaises(ValueError):
            neo_tts_length_text(-1)

    def test_rejects_bool_and_non_int(self):
        with self.assertRaises(TypeError):
            neo_tts_length_text(True)
        with self.assertRaises(TypeError):
            neo_tts_length_text(1.5)


if __name__ == "__main__":
    unittest.main()
