import unittest

from neo_eval_gap_text import neo_eval_gap_text


class NeoEvalGapTextTest(unittest.TestCase):
    # 正常系: 0 と正の差を小数第 1 位の表示にする

    def test_zero_gap(self):
        self.assertEqual(neo_eval_gap_text(0.0), "最良から 0.0 点差")

    def test_positive_gap_rounds_to_one_decimal(self):
        self.assertEqual(neo_eval_gap_text(2.345), "最良から 2.3 点差")

    def test_int_gap_is_accepted(self):
        self.assertEqual(neo_eval_gap_text(3), "最良から 3.0 点差")

    # 異常系: 負の差は ValueError、型違いは TypeError にする

    def test_negative_gap_is_value_error(self):
        with self.assertRaises(ValueError):
            neo_eval_gap_text(-0.1)

    def test_str_is_type_error(self):
        with self.assertRaises(TypeError):
            neo_eval_gap_text("1.0")

    def test_bool_is_type_error(self):
        with self.assertRaises(TypeError):
            neo_eval_gap_text(True)


if __name__ == "__main__":
    unittest.main()
