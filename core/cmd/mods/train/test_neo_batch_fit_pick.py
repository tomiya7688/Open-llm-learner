import unittest

from neo_batch_fit_pick import neo_batch_fit_pick


class NeoBatchFitPickTest(unittest.TestCase):
    # 正常系: 切り捨ての件数を確認する

    def test_exact_division(self):
        self.assertEqual(neo_batch_fit_pick(8.0, 2.0), 4)

    def test_floor_when_remainder(self):
        self.assertEqual(neo_batch_fit_pick(10.0, 3.0), 3)

    def test_just_below_next_integer(self):
        self.assertEqual(neo_batch_fit_pick(5.99, 1.0), 5)

    def test_one_item_fits_exactly(self):
        self.assertEqual(neo_batch_fit_pick(2.0, 2.0), 1)

    def test_int_inputs_accepted(self):
        self.assertEqual(neo_batch_fit_pick(16, 4), 4)

    def test_small_per_item_size(self):
        self.assertEqual(neo_batch_fit_pick(1.0, 0.25), 4)

    def test_returns_int(self):
        self.assertIsInstance(neo_batch_fit_pick(7.0, 2.0), int)

    def test_large_memory(self):
        self.assertEqual(neo_batch_fit_pick(1000.0, 0.5), 2000)

    # 異常系: 件数不足・範囲外・型違いを確認する

    def test_rejects_when_nothing_fits(self):
        with self.assertRaises(ValueError):
            neo_batch_fit_pick(1.0, 2.0)

    def test_rejects_zero_memory(self):
        with self.assertRaises(ValueError):
            neo_batch_fit_pick(0.0, 1.0)

    def test_rejects_negative_per_item(self):
        with self.assertRaises(ValueError):
            neo_batch_fit_pick(4.0, -1.0)

    def test_rejects_zero_per_item(self):
        with self.assertRaises(ValueError):
            neo_batch_fit_pick(4.0, 0.0)

    def test_rejects_nan(self):
        with self.assertRaises(ValueError):
            neo_batch_fit_pick(float("nan"), 1.0)

    def test_rejects_inf(self):
        with self.assertRaises(ValueError):
            neo_batch_fit_pick(4.0, float("inf"))

    def test_rejects_bool(self):
        with self.assertRaises(TypeError):
            neo_batch_fit_pick(True, 1.0)

    def test_rejects_str(self):
        with self.assertRaises(TypeError):
            neo_batch_fit_pick("8", 2.0)


if __name__ == "__main__":
    unittest.main()
