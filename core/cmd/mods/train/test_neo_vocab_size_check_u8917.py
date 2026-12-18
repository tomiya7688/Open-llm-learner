import unittest

from neo_vocab_size_check_u8917 import neo_vocab_size_check_u8917


class NeoVocabSizeCheckU8917Test(unittest.TestCase):
    # 正常系: 範囲内なら ok になることを確認する

    def test_ok_inside_range(self):
        self.assertEqual(neo_vocab_size_check_u8917(32000), {"ok": True, "problems": []})

    # 範囲境界: 1 と 500000 は ok、0 と 500001 は範囲外になることを確認する

    def test_boundaries(self):
        self.assertEqual(neo_vocab_size_check_u8917(1), {"ok": True, "problems": []})
        self.assertEqual(neo_vocab_size_check_u8917(500000), {"ok": True, "problems": []})
        self.assertEqual(
            neo_vocab_size_check_u8917(0),
            {"ok": False, "problems": ["語彙数が範囲外"]},
        )
        self.assertEqual(
            neo_vocab_size_check_u8917(500001),
            {"ok": False, "problems": ["語彙数が範囲外"]},
        )

    # 型エラー: bool・float・str を拒否することを確認する

    def test_rejects_bool_and_wrong_types(self):
        with self.assertRaises(TypeError):
            neo_vocab_size_check_u8917(True)
        with self.assertRaises(TypeError):
            neo_vocab_size_check_u8917(32000.0)
        with self.assertRaises(TypeError):
            neo_vocab_size_check_u8917("32000")


if __name__ == "__main__":
    unittest.main()
