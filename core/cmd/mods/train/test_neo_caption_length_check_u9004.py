import unittest

from neo_caption_length_check_u9004 import neo_caption_length_check_u9004


class NeoCaptionLengthCheckTest(unittest.TestCase):
    # 正常系: 上限以下の長さは ok とする

    def test_length_under_limit_is_ok(self):
        self.assertEqual(
            neo_caption_length_check_u9004(10, 100),
            {"ok": True, "problems": []},
        )

    # 範囲境界: 上限ちょうどは ok、1 字超えは問題とし、長さ 0 と上限 1 も確かめる

    def test_length_equal_to_limit_is_ok(self):
        self.assertTrue(neo_caption_length_check_u9004(100, 100)["ok"])

    def test_length_over_limit_reports_too_long(self):
        self.assertEqual(
            neo_caption_length_check_u9004(101, 100),
            {"ok": False, "problems": ["説明が長い"]},
        )

    def test_zero_length_and_limit_one_are_valid(self):
        self.assertTrue(neo_caption_length_check_u9004(0, 1)["ok"])

    def test_rejects_negative_length_and_zero_limit(self):
        with self.assertRaises(ValueError):
            neo_caption_length_check_u9004(-1, 10)
        with self.assertRaises(ValueError):
            neo_caption_length_check_u9004(0, 0)

    # 型エラー: int 以外（bool を含む）は TypeError とする

    def test_rejects_wrong_types(self):
        with self.assertRaises(TypeError):
            neo_caption_length_check_u9004(1.5, 10)
        with self.assertRaises(TypeError):
            neo_caption_length_check_u9004(1, True)


if __name__ == "__main__":
    unittest.main()
