import unittest

from neo_label_count_check import neo_label_count_check


class LabelCountCheckTest(unittest.TestCase):
    # 正常系: 2 件以上の件数と結果の形を確認する

    def test_two_is_ok(self):
        self.assertTrue(neo_label_count_check(2)["ok"])

    def test_three_is_ok(self):
        self.assertTrue(neo_label_count_check(3)["ok"])

    def test_large_is_ok(self):
        self.assertTrue(neo_label_count_check(1000)["ok"])

    def test_ok_problems_is_empty(self):
        self.assertEqual(neo_label_count_check(2)["problems"], [])

    def test_ok_exact_dict(self):
        self.assertEqual(neo_label_count_check(5), {"ok": True, "problems": []})

    def test_ok_value_is_bool(self):
        self.assertIsInstance(neo_label_count_check(2)["ok"], bool)

    def test_result_has_exactly_two_keys(self):
        self.assertEqual(set(neo_label_count_check(4).keys()), {"ok", "problems"})

    def test_each_call_returns_new_dict(self):
        self.assertIsNot(neo_label_count_check(2), neo_label_count_check(2))

    # 異常系: 2 件未満と型違いを確認する

    def test_one_is_not_ok(self):
        self.assertFalse(neo_label_count_check(1)["ok"])

    def test_zero_is_not_ok(self):
        self.assertFalse(neo_label_count_check(0)["ok"])

    def test_negative_is_not_ok(self):
        self.assertFalse(neo_label_count_check(-1)["ok"])

    def test_failure_message(self):
        self.assertEqual(neo_label_count_check(1)["problems"], ["ラベルが 2 件未満"])

    def test_string_raises_type_error(self):
        with self.assertRaises(TypeError):
            neo_label_count_check("2")

    def test_float_raises_type_error(self):
        with self.assertRaises(TypeError):
            neo_label_count_check(2.0)

    def test_bool_raises_type_error(self):
        with self.assertRaises(TypeError):
            neo_label_count_check(True)

    def test_none_raises_type_error(self):
        with self.assertRaises(TypeError):
            neo_label_count_check(None)


if __name__ == "__main__":
    unittest.main()
