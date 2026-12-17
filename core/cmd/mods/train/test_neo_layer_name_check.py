import unittest

from neo_layer_name_check import neo_layer_name_check


class NeoLayerNameCheckTest(unittest.TestCase):
    # 正常系: 命名規則に合う層名を確認する

    def test_simple_name_ok(self):
        self.assertEqual(neo_layer_name_check("conv1"), {"ok": True, "problems": []})

    def test_dotted_name_ok(self):
        self.assertTrue(neo_layer_name_check("encoder.layer.0")["ok"])

    def test_underscore_name_ok(self):
        self.assertTrue(neo_layer_name_check("attn_out_proj")["ok"])

    def test_single_letter_ok(self):
        self.assertTrue(neo_layer_name_check("a")["ok"])

    def test_digits_after_first_letter_ok(self):
        self.assertTrue(neo_layer_name_check("l12345")["ok"])

    def test_mixed_separators_ok(self):
        self.assertTrue(neo_layer_name_check("blocks.3_mlp.fc")["ok"])

    def test_problems_empty_when_ok(self):
        self.assertEqual(neo_layer_name_check("ok_name")["problems"], [])

    def test_uppercase_is_not_ok(self):
        self.assertEqual(
            neo_layer_name_check("Conv1"),
            {"ok": False, "problems": ["層名が不正"]},
        )

    # 拒否系: 先頭・文字種・空・型違いを確認する

    def test_leading_digit_is_not_ok(self):
        self.assertFalse(neo_layer_name_check("1conv")["ok"])

    def test_leading_underscore_is_not_ok(self):
        self.assertFalse(neo_layer_name_check("_conv")["ok"])

    def test_leading_dot_is_not_ok(self):
        self.assertFalse(neo_layer_name_check(".conv")["ok"])

    def test_space_is_not_ok(self):
        self.assertFalse(neo_layer_name_check("conv 1")["ok"])

    def test_hyphen_is_not_ok(self):
        self.assertFalse(neo_layer_name_check("conv-1")["ok"])

    def test_empty_is_not_ok(self):
        self.assertFalse(neo_layer_name_check("")["ok"])

    def test_non_str_raises_type_error(self):
        with self.assertRaises(TypeError):
            neo_layer_name_check(1)

    def test_bool_raises_type_error(self):
        with self.assertRaises(TypeError):
            neo_layer_name_check(True)


if __name__ == "__main__":
    unittest.main()
