import unittest

from neo_train_epoch_text import neo_train_epoch_text


class NeoTrainEpochTextTest(unittest.TestCase):
    # 正常系: 0 と正の整数を「周回 N」にする

    def test_formats_zero_and_positive(self):
        self.assertEqual(neo_train_epoch_text(0), "周回 0")
        self.assertEqual(neo_train_epoch_text(12), "周回 12")

    # 拒否系: 負は ValueError、型違い（bool を含む）は TypeError

    def test_rejects_negative(self):
        with self.assertRaises(ValueError):
            neo_train_epoch_text(-1)

    def test_rejects_bool_float_and_string(self):
        for value in (True, 1.0, "3"):
            with self.subTest(value=value):
                with self.assertRaises(TypeError):
                    neo_train_epoch_text(value)


if __name__ == "__main__":
    unittest.main()
