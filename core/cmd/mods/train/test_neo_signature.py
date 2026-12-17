# neo_signature の試験。標準ライブラリの unittest だけを使う。
# {"責務":{"module":"構造の署名の形式、空白の除去、層の順序の保持、不正な入力の拒否を試験する"}}
import unittest

from neo_signature import signature


class SignatureTest(unittest.TestCase):
    # {"責務":{"SignatureTest":"signature の形式と、拒否する入力を試験する"}}

    # 試験名: 固定の形式で署名が作られる
    def test_format(self):
        result = signature("attn,mlp", 64, 4, 16, 1000)
        self.assertEqual(result, "layers=attn,mlp;dim=64;heads=4;head_dim=16;vocab=1000")

    # 試験名: 層の並びの空白は除かれるが、順序は変わらない
    def test_whitespace_removed_and_order_kept(self):
        a = signature(" attn , mlp\n", 8, 2, 4, 10)
        b = signature("mlp,attn", 8, 2, 4, 10)
        self.assertEqual(a, "layers=attn,mlp;dim=8;heads=2;head_dim=4;vocab=10")
        self.assertNotEqual(a, b)

    # 試験名: 同じ入力からは同じ署名が作られる
    def test_same_input_gives_same_signature(self):
        self.assertEqual(signature("a,b", 2, 1, 2, 3), signature("a,b", 2, 1, 2, 3))

    # 試験名: 空の層の並び（空白のみを含む場合も）は ValueError になる
    def test_empty_layers_raise_value_error(self):
        with self.assertRaises(ValueError):
            signature("", 1, 1, 1, 1)
        with self.assertRaises(ValueError):
            signature("  \t ", 1, 1, 1, 1)

    # 試験名: 数値が 1 未満、または層の並びに区切り文字が入る時は ValueError になる
    def test_invalid_values_raise_value_error(self):
        with self.assertRaises(ValueError):
            signature("a", 0, 1, 1, 1)
        with self.assertRaises(ValueError):
            signature("a", 1, 1, 1, -5)
        with self.assertRaises(ValueError):
            signature("a;b", 1, 1, 1, 1)
        with self.assertRaises(ValueError):
            signature("a=b", 1, 1, 1, 1)

    # 試験名: 型が違う入力（層が文字列でない、数値が小数や文字列、bool）は TypeError になる
    def test_wrong_types_raise_type_error(self):
        with self.assertRaises(TypeError):
            signature(["a"], 1, 1, 1, 1)
        with self.assertRaises(TypeError):
            signature("a", 1.0, 1, 1, 1)
        with self.assertRaises(TypeError):
            signature("a", 1, "1", 1, 1)
        with self.assertRaises(TypeError):
            signature("a", 1, 1, True, 1)


if __name__ == "__main__":
    unittest.main()
