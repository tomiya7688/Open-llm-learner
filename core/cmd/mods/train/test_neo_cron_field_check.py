import unittest

from neo_cron_field_check import neo_cron_field_check


class NeoCronFieldCheckTest(unittest.TestCase):
    # 正常系: 空白区切りの 5 項目なら ok になることを確認する

    def test_standard_five_fields(self):
        result = neo_cron_field_check("0 0 * * *")
        self.assertTrue(result["ok"])
        self.assertEqual(result["problems"], [])

    def test_step_expression(self):
        self.assertTrue(neo_cron_field_check("*/5 * * * *")["ok"])

    def test_leading_and_trailing_spaces_are_ignored(self):
        self.assertTrue(neo_cron_field_check("  0 12 1 1 *  ")["ok"])

    def test_tab_separated(self):
        self.assertTrue(neo_cron_field_check("0\t0\t*\t*\t*")["ok"])

    def test_range_expression(self):
        self.assertTrue(neo_cron_field_check("0 0 * * 1-5")["ok"])

    def test_numeric_fields(self):
        self.assertTrue(neo_cron_field_check("30 2 15 6 0")["ok"])

    def test_consecutive_spaces_between_fields(self):
        self.assertTrue(neo_cron_field_check("15  *  *  *  *")["ok"])

    def test_ok_result_is_dict_with_bool(self):
        result = neo_cron_field_check("1 2 3 4 5")
        self.assertIsInstance(result, dict)
        self.assertIs(result["ok"], True)

    # 異常系: 項目数の違いと型違いを確認する

    def test_empty_string_is_not_ok(self):
        result = neo_cron_field_check("")
        self.assertFalse(result["ok"])
        self.assertEqual(len(result["problems"]), 1)

    def test_four_fields_is_not_ok(self):
        self.assertFalse(neo_cron_field_check("0 0 * *")["ok"])

    def test_six_fields_is_not_ok(self):
        self.assertFalse(neo_cron_field_check("0 0 * * * *")["ok"])

    def test_extra_word_is_not_ok(self):
        self.assertFalse(neo_cron_field_check("0 0 * * * extra")["ok"])

    def test_problem_message_is_recorded(self):
        result = neo_cron_field_check("0 0 * *")
        self.assertTrue(any("5" in p for p in result["problems"]))

    def test_rejects_none(self):
        with self.assertRaises(TypeError):
            neo_cron_field_check(None)

    def test_rejects_int(self):
        with self.assertRaises(TypeError):
            neo_cron_field_check(5)

    def test_rejects_list(self):
        with self.assertRaises(TypeError):
            neo_cron_field_check(["0 0 * * *"])

    def test_rejects_bytes(self):
        with self.assertRaises(TypeError):
            neo_cron_field_check(b"0 0 * * *")


if __name__ == "__main__":
    unittest.main()
