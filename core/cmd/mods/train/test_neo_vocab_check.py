"""neo_vocab_check の試験。正常系と拒否系を確かめる。"""

import unittest

from neo_vocab_check import check_vocab


class TestCheckVocab(unittest.TestCase):
    # 正常系: 範囲内の値は ok になること
    def test_in_range_is_ok(self):
        self.assertEqual(check_vocab(32000), {"ok": True, "problems": []})

    # 正常系: 両端の値 1 と 200000 は ok になること
    def test_boundaries_are_ok(self):
        self.assertTrue(check_vocab(1)["ok"])
        self.assertTrue(check_vocab(200000)["ok"])

    # 拒否系: 範囲外は problems に入り、例外にならないこと
    def test_out_of_range_is_reported(self):
        self.assertFalse(check_vocab(0)["ok"])
        self.assertFalse(check_vocab(200001)["ok"])
        self.assertTrue(check_vocab(-5)["problems"])

    # 拒否系: bool と非 int は TypeError
    def test_bool_and_non_int_raise_type_error(self):
        with self.assertRaises(TypeError):
            check_vocab(True)
        with self.assertRaises(TypeError):
            check_vocab("32000")


if __name__ == "__main__":
    unittest.main()
