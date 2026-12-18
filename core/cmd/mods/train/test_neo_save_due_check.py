import unittest

from neo_save_due_check import neo_save_due_check


class NeoSaveDueCheckNormalTest(unittest.TestCase):
    # 正常系: 倍数判定と 0 の扱いを確認する

    def test_multiple_is_due(self):
        self.assertTrue(neo_save_due_check(100, 100))

    def test_second_multiple_is_due(self):
        self.assertTrue(neo_save_due_check(200, 100))

    def test_non_multiple_is_not_due(self):
        self.assertFalse(neo_save_due_check(150, 100))

    def test_zero_step_is_not_due(self):
        self.assertFalse(neo_save_due_check(0, 100))

    def test_every_one_always_due_above_zero(self):
        self.assertTrue(neo_save_due_check(7, 1))

    def test_every_one_zero_step_not_due(self):
        self.assertFalse(neo_save_due_check(0, 1))

    def test_large_multiple_is_due(self):
        self.assertTrue(neo_save_due_check(1000000, 250000))

    def test_returns_bool(self):
        self.assertIs(neo_save_due_check(5, 5), True)

    def test_off_by_one_is_not_due(self):
        self.assertFalse(neo_save_due_check(101, 100))

    def test_every_larger_than_step_not_due(self):
        self.assertFalse(neo_save_due_check(3, 10))


class NeoSaveDueCheckErrorTest(unittest.TestCase):
    # 異常系: 型違いと範囲外を確認する

    def test_step_float_raises_type_error(self):
        with self.assertRaises(TypeError):
            neo_save_due_check(10.0, 5)

    def test_every_float_raises_type_error(self):
        with self.assertRaises(TypeError):
            neo_save_due_check(10, 5.0)

    def test_step_bool_raises_type_error(self):
        with self.assertRaises(TypeError):
            neo_save_due_check(True, 1)

    def test_every_bool_raises_type_error(self):
        with self.assertRaises(TypeError):
            neo_save_due_check(10, False)

    def test_step_string_raises_type_error(self):
        with self.assertRaises(TypeError):
            neo_save_due_check("10", 5)

    def test_negative_step_raises_value_error(self):
        with self.assertRaises(ValueError):
            neo_save_due_check(-1, 5)

    def test_every_zero_raises_value_error(self):
        with self.assertRaises(ValueError):
            neo_save_due_check(10, 0)

    def test_every_negative_raises_value_error(self):
        with self.assertRaises(ValueError):
            neo_save_due_check(10, -5)

    def test_none_step_raises_type_error(self):
        with self.assertRaises(TypeError):
            neo_save_due_check(None, 5)


if __name__ == "__main__":
    unittest.main()
