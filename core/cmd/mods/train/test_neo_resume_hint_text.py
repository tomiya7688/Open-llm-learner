import unittest

from neo_resume_hint_text import neo_resume_hint_text


class NeoResumeHintTextTest(unittest.TestCase):
    # 正常系: 件数ごとの案内文を確認する

    def test_three_checkpoints(self):
        self.assertEqual(neo_resume_hint_text(3), "3 件から再開できます")

    def test_zero_checkpoints_has_no_position(self):
        self.assertEqual(neo_resume_hint_text(0), "再開できる位置がありません")

    def test_one_checkpoint(self):
        self.assertEqual(neo_resume_hint_text(1), "1 件から再開できます")

    def test_ten_checkpoints(self):
        self.assertEqual(neo_resume_hint_text(10), "10 件から再開できます")

    def test_large_count_is_shown_as_is(self):
        self.assertEqual(neo_resume_hint_text(12345), "12345 件から再開できます")

    def test_returns_str(self):
        self.assertIsInstance(neo_resume_hint_text(2), str)

    def test_zero_differs_from_one(self):
        self.assertNotEqual(neo_resume_hint_text(0), neo_resume_hint_text(1))

    def test_same_input_gives_same_output(self):
        self.assertEqual(neo_resume_hint_text(5), neo_resume_hint_text(5))

    # 拒否系: 負の件数と型違いを確認する

    def test_minus_one_raises_value_error(self):
        with self.assertRaises(ValueError):
            neo_resume_hint_text(-1)

    def test_large_negative_raises_value_error(self):
        with self.assertRaises(ValueError):
            neo_resume_hint_text(-100)

    def test_float_raises_type_error(self):
        with self.assertRaises(TypeError):
            neo_resume_hint_text(1.0)

    def test_string_raises_type_error(self):
        with self.assertRaises(TypeError):
            neo_resume_hint_text("3")

    def test_none_raises_type_error(self):
        with self.assertRaises(TypeError):
            neo_resume_hint_text(None)

    def test_true_raises_type_error(self):
        with self.assertRaises(TypeError):
            neo_resume_hint_text(True)

    def test_false_raises_type_error(self):
        with self.assertRaises(TypeError):
            neo_resume_hint_text(False)

    def test_list_raises_type_error(self):
        with self.assertRaises(TypeError):
            neo_resume_hint_text([1])


if __name__ == "__main__":
    unittest.main()
