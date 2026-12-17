import unittest

from neo_vocab_size_check import neo_vocab_size_check


class NeoVocabSizeCheckTest(unittest.TestCase):
    # 正常系: 範囲内（両端を含む）の判定を確認する

    def test_lower_bound_is_ok(self):
        self.assertEqual(neo_vocab_size_check(256), {"ok": True, "problems": []})

    def test_upper_bound_is_ok(self):
        self.assertEqual(neo_vocab_size_check(200000), {"ok": True, "problems": []})

    def test_typical_size_is_ok(self):
        self.assertTrue(neo_vocab_size_check(32000)["ok"])

    def test_middle_value_is_ok(self):
        self.assertTrue(neo_vocab_size_check(1000)["ok"])

    def test_just_above_lower_bound_is_ok(self):
        self.assertTrue(neo_vocab_size_check(257)["ok"])

    def test_just_below_upper_bound_is_ok(self):
        self.assertTrue(neo_vocab_size_check(199999)["ok"])

    def test_ok_result_has_empty_problems(self):
        self.assertEqual(neo_vocab_size_check(50000)["problems"], [])

    def test_ok_for_default_gpt_like_size(self):
        self.assertTrue(neo_vocab_size_check(50257)["ok"])

    # 異常系: 範囲外と型違いを確認する

    def test_below_lower_bound_is_not_ok(self):
        self.assertEqual(
            neo_vocab_size_check(255),
            {"ok": False, "problems": ["語彙サイズが範囲外"]},
        )

    def test_above_upper_bound_is_not_ok(self):
        self.assertEqual(
            neo_vocab_size_check(200001),
            {"ok": False, "problems": ["語彙サイズが範囲外"]},
        )

    def test_zero_is_not_ok(self):
        self.assertFalse(neo_vocab_size_check(0)["ok"])

    def test_negative_is_not_ok(self):
        self.assertFalse(neo_vocab_size_check(-1)["ok"])

    def test_rejects_float(self):
        with self.assertRaises(TypeError):
            neo_vocab_size_check(32000.0)

    def test_rejects_bool_true(self):
        with self.assertRaises(TypeError):
            neo_vocab_size_check(True)

    def test_rejects_bool_false(self):
        with self.assertRaises(TypeError):
            neo_vocab_size_check(False)

    def test_rejects_string(self):
        with self.assertRaises(TypeError):
            neo_vocab_size_check("32000")


if __name__ == "__main__":
    unittest.main()
