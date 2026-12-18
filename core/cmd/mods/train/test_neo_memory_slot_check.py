import unittest

from neo_memory_slot_check import check_memory_slot


class CheckMemorySlotTest(unittest.TestCase):
    # 正常系: 規則に合う名前が ok になることを確認する

    def test_single_letter(self):
        self.assertEqual(check_memory_slot("a"), {"ok": True, "problems": []})

    def test_slot_with_underscore_and_digit(self):
        self.assertTrue(check_memory_slot("slot_1")["ok"])

    def test_alnum_mix(self):
        self.assertTrue(check_memory_slot("abc123")["ok"])

    def test_digits_only(self):
        self.assertTrue(check_memory_slot("0")["ok"])

    def test_leading_zero_name(self):
        self.assertTrue(check_memory_slot("memory_01")["ok"])

    def test_underscores_only(self):
        self.assertTrue(check_memory_slot("_")["ok"])

    def test_max_length_32(self):
        self.assertTrue(check_memory_slot("x" * 32)["ok"])

    def test_three_parts(self):
        self.assertTrue(check_memory_slot("a_b_c")["ok"])

    # 異常系: 規則外の名前は ok=False と problems で返し、型違いは TypeError とする

    def test_empty_name_is_not_ok(self):
        result = check_memory_slot("")
        self.assertFalse(result["ok"])
        self.assertTrue(len(result["problems"]) >= 1)

    def test_uppercase_is_not_ok(self):
        self.assertFalse(check_memory_slot("Slot")["ok"])

    def test_hyphen_is_not_ok(self):
        self.assertFalse(check_memory_slot("a-b")["ok"])

    def test_too_long_is_not_ok(self):
        self.assertFalse(check_memory_slot("x" * 33)["ok"])

    def test_japanese_is_not_ok(self):
        self.assertFalse(check_memory_slot("記憶")["ok"])

    def test_space_is_not_ok(self):
        self.assertFalse(check_memory_slot("a b")["ok"])

    def test_trailing_newline_is_not_ok(self):
        self.assertFalse(check_memory_slot("a\n")["ok"])

    def test_dot_is_not_ok(self):
        self.assertFalse(check_memory_slot("slot.1")["ok"])

    def test_non_str_raises_type_error(self):
        with self.assertRaises(TypeError):
            check_memory_slot(1)


if __name__ == "__main__":
    unittest.main()
