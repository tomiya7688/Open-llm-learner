"""neo_layer_count_check の試験。正常系と拒否系を確かめる。"""

import unittest

from neo_layer_count_check import check_layers


class TestCheckLayers(unittest.TestCase):
    # 正常系: 仕様どおりの並びは ok になり、問題は空であること
    def test_valid_layers_are_ok(self):
        self.assertEqual(check_layers("MWGA"), {"ok": True, "problems": []})
        self.assertTrue(check_layers("G")["ok"])

    # 正常系: 最後が A で終わる並びも ok になること
    def test_ends_with_a_is_ok(self):
        self.assertTrue(check_layers("MMWA")["ok"])

    # 拒否系: 使えない文字と最後の文字の違反を problems に入れ、例外にしないこと
    def test_bad_char_and_bad_last_are_reported(self):
        result = check_layers("MXW")
        self.assertFalse(result["ok"])
        self.assertTrue(any("使えない文字" in p for p in result["problems"]))
        self.assertTrue(any("最後の文字" in p for p in result["problems"]))

    # 拒否系: 空文字と 65 文字は長さの問題として報告すること
    def test_length_out_of_range_is_reported(self):
        self.assertFalse(check_layers("")["ok"])
        self.assertFalse(check_layers("M" * 63 + "G" + "G")["ok"])

    # 拒否系: 非 str は TypeError
    def test_non_str_raises_type_error(self):
        with self.assertRaises(TypeError):
            check_layers(["M", "G"])


if __name__ == "__main__":
    unittest.main()
