import unittest

from neo_data_pii_count_text import neo_data_pii_count_text


class NeoDataPiiCountTextTest(unittest.TestCase):
    # 正常系: 0 件は「疑いなし」、1 件以上は「疑い N 件」

    def test_zero_is_no_suspicion(self):
        self.assertEqual(neo_data_pii_count_text(0), "疑いなし")

    def test_one_is_formatted(self):
        self.assertEqual(neo_data_pii_count_text(1), "疑い 1 件")

    def test_large_count_is_formatted(self):
        self.assertEqual(neo_data_pii_count_text(1234), "疑い 1234 件")

    # 異常系: 型違い・負の値を拒否する

    def test_negative_raises_value_error(self):
        with self.assertRaises(ValueError):
            neo_data_pii_count_text(-1)

    def test_float_raises_type_error(self):
        with self.assertRaises(TypeError):
            neo_data_pii_count_text(2.0)

    def test_str_raises_type_error(self):
        with self.assertRaises(TypeError):
            neo_data_pii_count_text("3")

    def test_bool_raises_type_error(self):
        with self.assertRaises(TypeError):
            neo_data_pii_count_text(True)


if __name__ == "__main__":
    unittest.main()
