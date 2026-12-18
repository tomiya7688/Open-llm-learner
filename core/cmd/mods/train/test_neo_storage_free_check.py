import unittest

from neo_storage_free_check import neo_storage_free_check as f


# 正常系と異常系を確かめる試験（空き容量の判定）
class TestNeoStorageFreeCheck(unittest.TestCase):
    def test_free_larger_than_need_is_ok(self):
        self.assertTrue(f(10.0, 5.0))

    def test_free_equal_to_need_is_ok(self):
        self.assertTrue(f(5.0, 5.0))

    def test_free_just_below_need_is_not_ok(self):
        self.assertFalse(f(4.9, 5.0))

    def test_zero_free_and_zero_need_is_ok(self):
        self.assertTrue(f(0.0, 0.0))

    def test_int_free_with_float_need_is_ok(self):
        self.assertTrue(f(100, 50.5))

    def test_zero_free_with_positive_need_is_not_ok(self):
        self.assertFalse(f(0.0, 1.0))

    def test_equal_fractional_values_is_ok(self):
        self.assertTrue(f(2.5, 2.5))

    def test_large_values_short_by_one_is_not_ok(self):
        self.assertFalse(f(1e9, 1e9 + 1))

    def test_negative_free_raises_value_error(self):
        with self.assertRaises(ValueError):
            f(-1.0, 1.0)

    def test_negative_need_raises_value_error(self):
        with self.assertRaises(ValueError):
            f(1.0, -0.5)

    def test_nan_free_raises_value_error(self):
        with self.assertRaises(ValueError):
            f(float("nan"), 1.0)

    def test_infinite_need_raises_value_error(self):
        with self.assertRaises(ValueError):
            f(1.0, float("inf"))

    def test_bool_free_raises_type_error(self):
        with self.assertRaises(TypeError):
            f(True, 1.0)

    def test_bool_need_raises_type_error(self):
        with self.assertRaises(TypeError):
            f(1.0, True)

    def test_string_free_raises_type_error(self):
        with self.assertRaises(TypeError):
            f("1", 1.0)

    def test_none_need_raises_type_error(self):
        with self.assertRaises(TypeError):
            f(1.0, None)


if __name__ == "__main__":
    unittest.main()
