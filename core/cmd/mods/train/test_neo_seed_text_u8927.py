import unittest

from neo_seed_text_u8927 import neo_seed_text_u8927


class NeoSeedTextU8927Test(unittest.TestCase):
    # 正常系: シードを「seed N」の形にする

    def test_typical_seed(self):
        self.assertEqual(neo_seed_text_u8927(42), "seed 42")

    # 範囲境界: 0 と 2147483647 は受け付け、外側は ValueError

    def test_lower_bound_is_ok(self):
        self.assertEqual(neo_seed_text_u8927(0), "seed 0")

    def test_upper_bound_is_ok(self):
        self.assertEqual(neo_seed_text_u8927(2147483647), "seed 2147483647")

    def test_below_lower_bound_raises_value_error(self):
        with self.assertRaises(ValueError):
            neo_seed_text_u8927(-1)

    def test_above_upper_bound_raises_value_error(self):
        with self.assertRaises(ValueError):
            neo_seed_text_u8927(2147483648)

    # 型エラー

    def test_float_raises_type_error(self):
        with self.assertRaises(TypeError):
            neo_seed_text_u8927(1.0)

    def test_bool_raises_type_error(self):
        with self.assertRaises(TypeError):
            neo_seed_text_u8927(True)


if __name__ == "__main__":
    unittest.main()
