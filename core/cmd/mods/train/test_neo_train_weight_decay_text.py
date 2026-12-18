import unittest

from neo_train_weight_decay_text import neo_train_weight_decay_text


class NeoTrainWeightDecayTextTest(unittest.TestCase):
    # 減衰を「減衰 N.NNN」（小数第3位）の形にすることを確かめる
    def test_formats_with_three_decimals(self):
        self.assertEqual(neo_train_weight_decay_text(0.1), "減衰 0.100")
        self.assertEqual(neo_train_weight_decay_text(0.0), "減衰 0.000")
        self.assertEqual(neo_train_weight_decay_text(0.0005), "減衰 0.001")

    # 整数の 0 も数として受け付けることを確かめる
    def test_accepts_int_zero(self):
        self.assertEqual(neo_train_weight_decay_text(0), "減衰 0.000")

    # 負の値は ValueError になることを確かめる
    def test_rejects_negative_with_value_error(self):
        with self.assertRaises(ValueError):
            neo_train_weight_decay_text(-0.1)

    # NaN と無限大は表示できないので ValueError になることを確かめる
    def test_rejects_non_finite_with_value_error(self):
        for bad in (float("nan"), float("inf")):
            with self.subTest(value=bad):
                with self.assertRaises(ValueError):
                    neo_train_weight_decay_text(bad)

    # 型違いは TypeError になることを確かめる
    def test_rejects_wrong_type_with_type_error(self):
        for bad in ("0.1", None):
            with self.subTest(value=bad):
                with self.assertRaises(TypeError):
                    neo_train_weight_decay_text(bad)

    # bool を数として扱わず拒否することを確かめる
    def test_rejects_bool_as_number(self):
        with self.assertRaises(TypeError):
            neo_train_weight_decay_text(False)


if __name__ == "__main__":
    unittest.main()
