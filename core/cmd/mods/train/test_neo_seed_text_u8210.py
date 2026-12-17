import unittest

from neo_seed_text_u8210 import seed_text


class SeedTextTest(unittest.TestCase):
    # {"責務": {"SeedTextTest": "seed_text の表示形式・範囲の境界・拒否する入力を試験する"}}

    # 正常系: 表示形式と範囲内の値を確認する

    def test_formats_seed_text(self):
        self.assertEqual(seed_text(42), "seed 42")

    def test_zero_is_allowed(self):
        self.assertEqual(seed_text(0), "seed 0")

    def test_upper_bound_is_allowed(self):
        self.assertEqual(seed_text(2**32 - 1), "seed 4294967295")

    def test_one_hundred_twenty_three_four_five(self):
        self.assertEqual(seed_text(12345), "seed 12345")

    def test_one(self):
        self.assertEqual(seed_text(1), "seed 1")

    def test_one_hundred(self):
        self.assertEqual(seed_text(100), "seed 100")

    def test_returns_str(self):
        self.assertIsInstance(seed_text(7), str)

    def test_repeated_call_is_consistent(self):
        self.assertEqual(seed_text(42), seed_text(42))

    # 異常系: 範囲外は ValueError、型違い（bool を含む）は TypeError

    def test_negative_is_rejected(self):
        with self.assertRaises(ValueError):
            seed_text(-1)

    def test_large_negative_is_rejected(self):
        with self.assertRaises(ValueError):
            seed_text(-100)

    def test_two_pow_32_is_rejected(self):
        with self.assertRaises(ValueError):
            seed_text(2**32)

    def test_bool_true_is_rejected(self):
        with self.assertRaises(TypeError):
            seed_text(True)

    def test_bool_false_is_rejected(self):
        with self.assertRaises(TypeError):
            seed_text(False)

    def test_str_is_rejected(self):
        with self.assertRaises(TypeError):
            seed_text("42")

    def test_float_is_rejected(self):
        with self.assertRaises(TypeError):
            seed_text(1.0)

    def test_none_is_rejected(self):
        with self.assertRaises(TypeError):
            seed_text(None)


if __name__ == "__main__":
    unittest.main()
