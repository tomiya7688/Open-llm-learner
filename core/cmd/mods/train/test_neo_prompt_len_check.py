import unittest

from neo_prompt_len_check import check_prompt_len


class CheckPromptLenTest(unittest.TestCase):
    # 正常系: 範囲内（1 以上 8000 以下）が ok になることを確認する

    def test_min_is_ok(self):
        self.assertEqual(check_prompt_len(1), {"ok": True, "problems": []})

    def test_max_is_ok(self):
        self.assertEqual(check_prompt_len(8000), {"ok": True, "problems": []})

    def test_middle_is_ok(self):
        self.assertTrue(check_prompt_len(100)["ok"])

    def test_just_below_max_is_ok(self):
        self.assertTrue(check_prompt_len(7999)["ok"])

    def test_just_above_min_is_ok(self):
        self.assertTrue(check_prompt_len(2)["ok"])

    def test_ok_result_has_empty_problems(self):
        self.assertEqual(check_prompt_len(500)["problems"], [])

    def test_ok_flag_is_true_for_max(self):
        self.assertIs(check_prompt_len(8000)["ok"], True)

    def test_ok_flag_is_true_for_min(self):
        self.assertIs(check_prompt_len(1)["ok"], True)

    def test_typical_prompt_length_is_ok(self):
        self.assertTrue(check_prompt_len(1234)["ok"])

    # 異常系: 範囲外は problems、型違いは TypeError を確認する

    def test_zero_reports_out_of_range(self):
        self.assertEqual(
            check_prompt_len(0), {"ok": False, "problems": ["文字数が範囲外"]}
        )

    def test_over_max_reports_out_of_range(self):
        self.assertEqual(
            check_prompt_len(8001), {"ok": False, "problems": ["文字数が範囲外"]}
        )

    def test_negative_reports_out_of_range(self):
        self.assertFalse(check_prompt_len(-1)["ok"])

    def test_large_negative_reports_out_of_range(self):
        self.assertFalse(check_prompt_len(-100)["ok"])

    def test_huge_value_reports_out_of_range(self):
        self.assertFalse(check_prompt_len(10**9)["ok"])

    def test_true_raises_type_error(self):
        with self.assertRaises(TypeError):
            check_prompt_len(True)

    def test_false_raises_type_error(self):
        with self.assertRaises(TypeError):
            check_prompt_len(False)

    def test_string_raises_type_error(self):
        with self.assertRaises(TypeError):
            check_prompt_len("10")

    def test_float_raises_type_error(self):
        with self.assertRaises(TypeError):
            check_prompt_len(10.0)

    def test_none_raises_type_error(self):
        with self.assertRaises(TypeError):
            check_prompt_len(None)


if __name__ == "__main__":
    unittest.main()
