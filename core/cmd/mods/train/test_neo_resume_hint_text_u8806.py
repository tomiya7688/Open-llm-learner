import unittest

from neo_resume_hint_text_u8806 import neo_resume_hint_text_u8806


class NeoResumeHintTextU8806Test(unittest.TestCase):
    # 正常系: 0 と 1 以上の表示を確認する

    def test_zero_means_start_from_beginning(self):
        self.assertEqual(neo_resume_hint_text_u8806(0), "最初から開始します")

    def test_positive_step_shows_resume_point(self):
        self.assertEqual(neo_resume_hint_text_u8806(1), "ステップ 1 から再開できます")
        self.assertEqual(neo_resume_hint_text_u8806(1200), "ステップ 1200 から再開できます")

    # 拒否系: 範囲外と型違いを確認する

    def test_rejects_negative_step(self):
        with self.assertRaises(ValueError):
            neo_resume_hint_text_u8806(-1)

    def test_rejects_bool_and_wrong_types(self):
        with self.assertRaises(TypeError):
            neo_resume_hint_text_u8806(True)
        with self.assertRaises(TypeError):
            neo_resume_hint_text_u8806(1.0)


if __name__ == "__main__":
    unittest.main()
