import unittest

from neo_accuracy_percent_text_u8429 import accuracy_percent_text_u8429


class TestAccuracyPercentTextNormal(unittest.TestCase):
    # 正常系: 正解数と総数から「正答率 NN.N%」を作る

    def test_zero_correct(self):
        self.assertEqual(accuracy_percent_text_u8429(0, 10), "正答率 0.0%")

    def test_one_third_rounds_down(self):
        self.assertEqual(accuracy_percent_text_u8429(1, 3), "正答率 33.3%")

    def test_two_thirds_rounds_up(self):
        self.assertEqual(accuracy_percent_text_u8429(2, 3), "正答率 66.7%")

    def test_all_correct(self):
        self.assertEqual(accuracy_percent_text_u8429(10, 10), "正答率 100.0%")

    def test_one_of_eight(self):
        self.assertEqual(accuracy_percent_text_u8429(1, 8), "正答率 12.5%")

    def test_one_of_one(self):
        self.assertEqual(accuracy_percent_text_u8429(1, 1), "正答率 100.0%")

    def test_five_of_eight(self):
        self.assertEqual(accuracy_percent_text_u8429(5, 8), "正答率 62.5%")

    def test_half_rounds_up(self):
        self.assertEqual(accuracy_percent_text_u8429(1, 400), "正答率 0.3%")

    def test_one_of_forty(self):
        self.assertEqual(accuracy_percent_text_u8429(1, 40), "正答率 2.5%")


class TestAccuracyPercentTextErrors(unittest.TestCase):
    # 異常系: 型違いは TypeError、範囲外は ValueError

    def test_correct_above_total_value_error(self):
        with self.assertRaises(ValueError):
            accuracy_percent_text_u8429(11, 10)

    def test_total_zero_value_error(self):
        with self.assertRaises(ValueError):
            accuracy_percent_text_u8429(0, 0)

    def test_correct_negative_value_error(self):
        with self.assertRaises(ValueError):
            accuracy_percent_text_u8429(-1, 10)

    def test_total_negative_value_error(self):
        with self.assertRaises(ValueError):
            accuracy_percent_text_u8429(1, -3)

    def test_correct_bool_type_error(self):
        with self.assertRaises(TypeError):
            accuracy_percent_text_u8429(True, 10)

    def test_total_float_type_error(self):
        with self.assertRaises(TypeError):
            accuracy_percent_text_u8429(2, 2.0)

    def test_correct_str_type_error(self):
        with self.assertRaises(TypeError):
            accuracy_percent_text_u8429("1", 10)

    def test_total_none_type_error(self):
        with self.assertRaises(TypeError):
            accuracy_percent_text_u8429(1, None)

    def test_total_bool_type_error(self):
        with self.assertRaises(TypeError):
            accuracy_percent_text_u8429(1, True)


if __name__ == "__main__":
    unittest.main()
