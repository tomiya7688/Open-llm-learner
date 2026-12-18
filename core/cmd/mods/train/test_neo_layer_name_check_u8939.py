import unittest

from neo_layer_name_check_u8939 import layer_name_check


class LayerNameCheckTest(unittest.TestCase):
    # 正常系: 規則に合う名前は ok になることを確認する

    def test_valid_names_are_ok(self):
        self.assertEqual(layer_name_check("attn.q_proj"), {"ok": True, "problems": []})
        self.assertEqual(layer_name_check("_head"), {"ok": True, "problems": []})

    # 範囲境界: 長さの上限と先頭文字を確認する

    def test_length_128_is_ok_and_129_is_not(self):
        ok_name = "a" * 128
        ng_name = "a" * 129
        self.assertTrue(layer_name_check(ok_name)["ok"])
        self.assertFalse(layer_name_check(ng_name)["ok"])

    def test_digit_first_or_empty_is_not_ok(self):
        self.assertFalse(layer_name_check("1layer")["ok"])
        self.assertFalse(layer_name_check("")["ok"])

    def test_trailing_newline_is_not_ok(self):
        self.assertFalse(layer_name_check("layer\n")["ok"])

    # 型エラー: str 以外を拒否する

    def test_rejects_non_str(self):
        with self.assertRaises(TypeError):
            layer_name_check(None)
        with self.assertRaises(TypeError):
            layer_name_check(b"layer")


if __name__ == "__main__":
    unittest.main()
