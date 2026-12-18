import unittest

from neo_storage_used_text import neo_storage_used_text


class NeoStorageUsedTextTest(unittest.TestCase):
    # 正常系: 整数切捨ての使用率と上限 100 の扱いを確認する

    def test_half_used(self):
        self.assertEqual(neo_storage_used_text(50, 100), "使用 50%")

    def test_empty(self):
        self.assertEqual(neo_storage_used_text(0, 100), "使用 0%")

    def test_exactly_full(self):
        self.assertEqual(neo_storage_used_text(100, 100), "使用 100%")

    def test_over_total_is_capped(self):
        self.assertEqual(neo_storage_used_text(120, 100), "使用 100%")

    def test_truncates_not_rounds(self):
        self.assertEqual(neo_storage_used_text(1, 3), "使用 33%")

    def test_float_boundary_uses_decimal(self):
        self.assertEqual(neo_storage_used_text(0.29, 1.0), "使用 29%")

    def test_quarter(self):
        self.assertEqual(neo_storage_used_text(2.5, 10), "使用 25%")

    def test_just_below_full_truncates_to_99(self):
        self.assertEqual(neo_storage_used_text(99.9, 100), "使用 99%")

    def test_equal_used_and_total(self):
        self.assertEqual(neo_storage_used_text(7, 7), "使用 100%")

    # 異常系: 範囲外、有限性、型違い（bool を含む）を確認する

    def test_rejects_negative_used(self):
        with self.assertRaises(ValueError):
            neo_storage_used_text(-1, 10)

    def test_rejects_zero_total(self):
        with self.assertRaises(ValueError):
            neo_storage_used_text(5, 0)

    def test_rejects_negative_total(self):
        with self.assertRaises(ValueError):
            neo_storage_used_text(5, -1)

    def test_rejects_nan_used(self):
        with self.assertRaises(ValueError):
            neo_storage_used_text(float("nan"), 10)

    def test_rejects_infinite_total(self):
        with self.assertRaises(ValueError):
            neo_storage_used_text(5, float("inf"))

    def test_rejects_bool_used(self):
        with self.assertRaises(TypeError):
            neo_storage_used_text(True, 10)

    def test_rejects_bool_total(self):
        with self.assertRaises(TypeError):
            neo_storage_used_text(5, False)

    def test_rejects_str_used(self):
        with self.assertRaises(TypeError):
            neo_storage_used_text("5", 10)

    def test_rejects_none_used(self):
        with self.assertRaises(TypeError):
            neo_storage_used_text(None, 10)

    def test_rejects_str_total(self):
        with self.assertRaises(TypeError):
            neo_storage_used_text(5, "10")


if __name__ == "__main__":
    unittest.main()
