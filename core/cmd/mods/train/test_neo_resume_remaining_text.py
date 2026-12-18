import unittest

from neo_resume_remaining_text import neo_resume_remaining_text


class NeoResumeRemainingTextTest(unittest.TestCase):
    # 正常系: 残りがあれば「残り N ステップ」
    def test_remaining_steps_text(self):
        self.assertEqual(neo_resume_remaining_text(250), "残り 250 ステップ")

    # 境界: 0 は「完了」
    def test_zero_is_done(self):
        self.assertEqual(neo_resume_remaining_text(0), "完了")

    # 境界: 1 は単数でも「残り 1 ステップ」
    def test_one_step(self):
        self.assertEqual(neo_resume_remaining_text(1), "残り 1 ステップ")

    # 型エラー: bool は TypeError
    def test_bool_raises_type_error(self):
        with self.assertRaises(TypeError):
            neo_resume_remaining_text(False)

    # 型エラー: str や float は TypeError
    def test_non_int_raises_type_error(self):
        with self.assertRaises(TypeError):
            neo_resume_remaining_text("10")
        with self.assertRaises(TypeError):
            neo_resume_remaining_text(1.0)

    # 範囲外: 負の値は ValueError
    def test_negative_raises_value_error(self):
        with self.assertRaises(ValueError):
            neo_resume_remaining_text(-1)


if __name__ == "__main__":
    unittest.main()
