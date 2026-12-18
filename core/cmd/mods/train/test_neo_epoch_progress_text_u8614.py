import unittest

from neo_epoch_progress_text_u8614 import neo_epoch_progress_text_u8614


class NeoEpochProgressTextTest(unittest.TestCase):
    # 正常系: 表示形式と割合の整数切捨てを確認する

    def test_formats_progress(self):
        self.assertEqual(neo_epoch_progress_text_u8614(3, 10), "エポック 3/10（30%）")

    def test_percent_is_floored(self):
        self.assertEqual(neo_epoch_progress_text_u8614(1, 3), "エポック 1/3（33%）")

    def test_zero_and_complete(self):
        self.assertEqual(neo_epoch_progress_text_u8614(0, 5), "エポック 0/5（0%）")
        self.assertEqual(neo_epoch_progress_text_u8614(5, 5), "エポック 5/5（100%）")

    # 拒否系: 範囲外と型違いを確認する

    def test_rejects_out_of_range(self):
        with self.assertRaises(ValueError):
            neo_epoch_progress_text_u8614(11, 10)
        with self.assertRaises(ValueError):
            neo_epoch_progress_text_u8614(-1, 10)
        with self.assertRaises(ValueError):
            neo_epoch_progress_text_u8614(0, 0)

    def test_rejects_bool_and_wrong_types(self):
        with self.assertRaises(TypeError):
            neo_epoch_progress_text_u8614(True, 10)
        with self.assertRaises(TypeError):
            neo_epoch_progress_text_u8614(3, 10.0)


if __name__ == "__main__":
    unittest.main()
