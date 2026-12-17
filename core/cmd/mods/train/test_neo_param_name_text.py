import unittest

from neo_param_name_text import neo_param_name_text


class NeoParamNameTextTest(unittest.TestCase):
    # 正常系: 末尾の部分名の取り出しを確認する

    def test_takes_last_part(self):
        self.assertEqual(neo_param_name_text("layer.0.weight"), "weight")

    def test_no_dot_returns_whole_name(self):
        self.assertEqual(neo_param_name_text("bias"), "bias")

    def test_two_parts(self):
        self.assertEqual(neo_param_name_text("fc.bias"), "bias")

    def test_deep_path(self):
        self.assertEqual(neo_param_name_text("a.b.c.d.weight"), "weight")

    def test_numeric_last_part(self):
        self.assertEqual(neo_param_name_text("blocks.12"), "12")

    def test_underscore_kept(self):
        self.assertEqual(neo_param_name_text("attn.q_proj.weight"), "weight")

    def test_single_char_name(self):
        self.assertEqual(neo_param_name_text("w"), "w")

    def test_returns_str(self):
        self.assertIsInstance(neo_param_name_text("x.y"), str)

    # 拒否系: 空・型違い（bool を含む）を確認する

    def test_empty_raises_value_error(self):
        with self.assertRaises(ValueError):
            neo_param_name_text("")

    def test_trailing_dot_raises_value_error(self):
        with self.assertRaises(ValueError):
            neo_param_name_text("layer.")

    def test_none_raises_type_error(self):
        with self.assertRaises(TypeError):
            neo_param_name_text(None)

    def test_int_raises_type_error(self):
        with self.assertRaises(TypeError):
            neo_param_name_text(3)

    def test_bytes_raises_type_error(self):
        with self.assertRaises(TypeError):
            neo_param_name_text(b"weight")

    def test_bool_raises_type_error(self):
        with self.assertRaises(TypeError):
            neo_param_name_text(False)


if __name__ == "__main__":
    unittest.main()
