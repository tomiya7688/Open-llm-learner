import unittest

from neo_quant_bits_check_u8436 import neo_quant_bits_check_u8436


class NeoQuantBitsCheckU8436Test(unittest.TestCase):
    # 正常系: 対応値の判定を確認する

    def test_four_bits_is_ok(self):
        self.assertEqual(neo_quant_bits_check_u8436(4), {"ok": True, "problems": []})

    def test_eight_bits_is_ok(self):
        self.assertEqual(neo_quant_bits_check_u8436(8), {"ok": True, "problems": []})

    def test_sixteen_bits_is_ok(self):
        self.assertEqual(neo_quant_bits_check_u8436(16), {"ok": True, "problems": []})

    def test_ok_result_has_empty_problems(self):
        result = neo_quant_bits_check_u8436(8)
        self.assertTrue(result["ok"])
        self.assertEqual(result["problems"], [])

    def test_unsupported_value_is_not_ok(self):
        result = neo_quant_bits_check_u8436(2)
        self.assertFalse(result["ok"])
        self.assertEqual(len(result["problems"]), 1)

    def test_problem_message_names_allowed_values(self):
        result = neo_quant_bits_check_u8436(32)
        self.assertIn("4・8・16", result["problems"][0])

    def test_zero_is_not_ok(self):
        self.assertFalse(neo_quant_bits_check_u8436(0)["ok"])

    def test_negative_value_is_not_ok(self):
        self.assertFalse(neo_quant_bits_check_u8436(-8)["ok"])

    # 異常系: 型違いと非対応値を確認する

    def test_bool_raises_type_error(self):
        with self.assertRaises(TypeError):
            neo_quant_bits_check_u8436(True)

    def test_false_raises_type_error(self):
        with self.assertRaises(TypeError):
            neo_quant_bits_check_u8436(False)

    def test_float_raises_type_error(self):
        with self.assertRaises(TypeError):
            neo_quant_bits_check_u8436(8.0)

    def test_string_raises_type_error(self):
        with self.assertRaises(TypeError):
            neo_quant_bits_check_u8436("8")

    def test_none_raises_type_error(self):
        with self.assertRaises(TypeError):
            neo_quant_bits_check_u8436(None)

    def test_list_raises_type_error(self):
        with self.assertRaises(TypeError):
            neo_quant_bits_check_u8436([8])

    def test_neighbor_values_are_not_ok(self):
        for bits in (3, 5, 7, 9, 15, 17):
            with self.subTest(bits=bits):
                self.assertFalse(neo_quant_bits_check_u8436(bits)["ok"])

    def test_large_value_is_not_ok(self):
        self.assertFalse(neo_quant_bits_check_u8436(1024)["ok"])


if __name__ == "__main__":
    unittest.main()
