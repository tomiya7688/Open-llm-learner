import unittest

from neo_speech_rate_check import neo_speech_rate_check


class NeoSpeechRateCheckTest(unittest.TestCase):
    # 正常系: 境界値（0.5・2.0）を含めて ok になる

    def test_accepts_boundaries(self):
        self.assertEqual(neo_speech_rate_check(0.5), {"ok": True, "problems": []})
        self.assertEqual(neo_speech_rate_check(2.0), {"ok": True, "problems": []})
        self.assertEqual(neo_speech_rate_check(1), {"ok": True, "problems": []})

    # 拒否系: 範囲外は problems に理由を入れ、型違いは TypeError にする

    def test_reports_out_of_range(self):
        expected = {"ok": False, "problems": ["速度の範囲外"]}
        self.assertEqual(neo_speech_rate_check(0.49), expected)
        self.assertEqual(neo_speech_rate_check(2.01), expected)
        self.assertEqual(neo_speech_rate_check(float("nan")), expected)

    def test_rejects_bool_and_non_number(self):
        with self.assertRaises(TypeError):
            neo_speech_rate_check(True)
        with self.assertRaises(TypeError):
            neo_speech_rate_check("1.0")


if __name__ == "__main__":
    unittest.main()
