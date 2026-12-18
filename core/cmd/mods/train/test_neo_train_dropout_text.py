import unittest

from neo_train_dropout_text import neo_train_dropout_text


class NeoTrainDropoutTextTest(unittest.TestCase):
    # 割合を百分率にして「脱落 N%」の形にすることを確かめる
    def test_formats_as_percent(self):
        self.assertEqual(neo_train_dropout_text(0.1), "脱落 10%")
        self.assertEqual(neo_train_dropout_text(0.0), "脱落 0%")
        self.assertEqual(neo_train_dropout_text(0.5), "脱落 50%")

    # 浮動小数の誤差が表示に出ないことを確かめる
    def test_hides_float_noise(self):
        self.assertEqual(neo_train_dropout_text(0.07), "脱落 7%")
        self.assertEqual(neo_train_dropout_text(0.125), "脱落 12.5%")

    # 範囲外は ValueError になることを確かめる
    def test_rejects_out_of_range_with_value_error(self):
        for bad in (-0.01, 0.51, float("nan")):
            with self.subTest(value=bad):
                with self.assertRaises(ValueError):
                    neo_train_dropout_text(bad)

    # 型違いは TypeError になることを確かめる
    def test_rejects_wrong_type_with_type_error(self):
        for bad in ("0.1", None):
            with self.subTest(value=bad):
                with self.assertRaises(TypeError):
                    neo_train_dropout_text(bad)

    # bool を数として扱わず拒否することを確かめる
    def test_rejects_bool_as_number(self):
        with self.assertRaises(TypeError):
            neo_train_dropout_text(True)


if __name__ == "__main__":
    unittest.main()
