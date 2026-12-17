# neo_signature_parse の試験。標準ライブラリの unittest だけを使う。
# {"責務":{"module":"署名の解析、順序の保持、値の型、区切り・重複・空の値などの拒否を試験する"}}
import unittest

from neo_signature_parse import parse_signature


class ParseSignatureTest(unittest.TestCase):
    # {"責務":{"ParseSignatureTest":"parse_signature の正常系と拒否系を試験する"}}

    # 試験名: 正式な形式の署名が、キーと値の dict になる
    def test_parse_full_signature(self):
        result = parse_signature("layers=attn,mlp;dim=64;heads=4;head_dim=16;vocab=1000")
        self.assertEqual(
            result,
            {"layers": "attn,mlp", "dim": "64", "heads": "4", "head_dim": "16", "vocab": "1000"},
        )

    # 試験名: キーの順は署名の並びどおりに保たれ、値は全て str のまま
    def test_order_kept_and_values_are_str(self):
        result = parse_signature("vocab=10;dim=8")
        self.assertEqual(list(result.keys()), ["vocab", "dim"])
        for value in result.values():
            self.assertIsInstance(value, str)

    # 試験名: 値の中の '=' は最初の '=' の後ろとしてそのまま残る
    def test_value_keeps_inner_equals(self):
        self.assertEqual(parse_signature("layers=x=y;dim=1"), {"layers": "x=y", "dim": "1"})

    # 試験名: 区切り ';' が無いと ValueError になる
    def test_no_separator_raises_value_error(self):
        with self.assertRaises(ValueError):
            parse_signature("layers=attn")

    # 試験名: キーが重複すると ValueError になる
    def test_duplicate_key_raises_value_error(self):
        with self.assertRaises(ValueError):
            parse_signature("dim=1;dim=2")

    # 試験名: 値が空、または '=' が無い部分があると ValueError になる
    def test_empty_value_or_missing_equals_raises_value_error(self):
        with self.assertRaises(ValueError):
            parse_signature("dim=;heads=1")
        with self.assertRaises(ValueError):
            parse_signature("layers;dim=1")

    # 試験名: 文字列でないと TypeError になる
    def test_non_str_raises_type_error(self):
        with self.assertRaises(TypeError):
            parse_signature(123)


if __name__ == "__main__":
    unittest.main()
