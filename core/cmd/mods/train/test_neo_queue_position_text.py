import unittest

from neo_queue_position_text import queue_position_text


class QueuePositionTextTest(unittest.TestCase):
    # 正常系: 順番と総数から一行の表示になることを確認する

    def test_middle_position(self):
        self.assertEqual(queue_position_text(2, 5), "5 件中 2 番目")

    def test_first_of_one(self):
        self.assertEqual(queue_position_text(1, 1), "1 件中 1 番目")

    def test_first_of_many(self):
        self.assertEqual(queue_position_text(1, 10), "10 件中 1 番目")

    def test_last_of_many(self):
        self.assertEqual(queue_position_text(10, 10), "10 件中 10 番目")

    def test_large_numbers(self):
        self.assertEqual(queue_position_text(999, 1000), "1000 件中 999 番目")

    def test_position_one_below_total(self):
        self.assertEqual(queue_position_text(4, 5), "5 件中 4 番目")

    def test_returns_str_type(self):
        self.assertIsInstance(queue_position_text(3, 3), str)

    def test_repeated_call_is_stable(self):
        self.assertEqual(queue_position_text(2, 3), queue_position_text(2, 3))

    # 異常系: 範囲外は ValueError、型違い（bool を含む）は TypeError を確認する

    def test_zero_pos_is_value_error(self):
        with self.assertRaises(ValueError):
            queue_position_text(0, 3)

    def test_negative_pos_is_value_error(self):
        with self.assertRaises(ValueError):
            queue_position_text(-1, 3)

    def test_zero_total_is_value_error(self):
        with self.assertRaises(ValueError):
            queue_position_text(1, 0)

    def test_pos_over_total_is_value_error(self):
        with self.assertRaises(ValueError):
            queue_position_text(4, 3)

    def test_bool_pos_is_type_error(self):
        with self.assertRaises(TypeError):
            queue_position_text(True, 3)

    def test_bool_total_is_type_error(self):
        with self.assertRaises(TypeError):
            queue_position_text(1, False)

    def test_float_pos_is_type_error(self):
        with self.assertRaises(TypeError):
            queue_position_text(1.0, 3)

    def test_str_total_is_type_error(self):
        with self.assertRaises(TypeError):
            queue_position_text(1, "3")


if __name__ == "__main__":
    unittest.main()
