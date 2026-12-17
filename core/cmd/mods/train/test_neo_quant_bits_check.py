import unittest

from neo_quant_bits_check import quant_bits_check


class QuantBitsCheckTest(unittest.TestCase):
    # 正常系: 許可された値はすべて問題なしとなることを確認する

    def test_allowed_bits_are_ok(self):
        for bits in (4, 8, 16, 32):
            with self.subTest(bits=bits):
                result = quant_bits_check(bits)
                self.assertTrue(result["ok"])
                self.assertEqual(result["bits"], bits)
                self.assertEqual(result["problems"], [])

    # 境界値: 許可値の近くの値は問題になることを確認する

    def test_neighbors_of_allowed_values_are_problems(self):
        for bits in (3, 5, 7, 31, 33, 64):
            with self.subTest(bits=bits):
                result = quant_bits_check(bits)
                self.assertFalse(result["ok"])
                self.assertEqual(len(result["problems"]), 1)
                self.assertIn(f"指定: {bits}", result["problems"][0])

    def test_problem_message_lists_allowed_values(self):
        result = quant_bits_check(12)
        self.assertEqual(len(result["problems"]), 1)
        self.assertIn("4・8・16・32", result["problems"][0])
        self.assertIn("指定: 12", result["problems"][0])

    def test_zero_and_negative_are_problems(self):
        for bits in (0, -8):
            with self.subTest(bits=bits):
                result = quant_bits_check(bits)
                self.assertFalse(result["ok"])
                self.assertEqual(result["bits"], bits)

    # 拒否系: 型違いは TypeError、許可外は problems で返ることを確認する

    def test_rejects_bool(self):
        with self.assertRaises(TypeError):
            quant_bits_check(True)
        with self.assertRaises(TypeError):
            quant_bits_check(False)

    def test_rejects_float_str_and_none(self):
        with self.assertRaises(TypeError):
            quant_bits_check(8.0)
        with self.assertRaises(TypeError):
            quant_bits_check("8")
        with self.assertRaises(TypeError):
            quant_bits_check(None)


if __name__ == "__main__":
    unittest.main()
