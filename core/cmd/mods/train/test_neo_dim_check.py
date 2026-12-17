"""neo_dim_check の試験。正常系と拒否系を確かめる。"""

import unittest

from neo_dim_check import check_dim


class TestCheckDim(unittest.TestCase):
    # 正常系: dim が heads で割り切れる組み合わせは ok になること
    def test_divisible_pair_is_ok(self):
        self.assertEqual(check_dim(512, 8), {"ok": True, "problems": []})
        self.assertTrue(check_dim(64, 64)["ok"])

    # 正常系: heads が 1 のときは常に割り切れること
    def test_single_head_is_ok(self):
        self.assertTrue(check_dim(7, 1)["ok"])

    # 拒否系: 割り切れない組み合わせは problems に入ること
    def test_not_divisible_is_reported(self):
        result = check_dim(10, 4)
        self.assertFalse(result["ok"])
        self.assertTrue(any("割り切れません" in p for p in result["problems"]))

    # 拒否系: 0 以下の値は problems に入り、ゼロ除算の例外にならないこと
    def test_zero_or_negative_is_reported(self):
        result = check_dim(0, 0)
        self.assertFalse(result["ok"])
        self.assertEqual(len(result["problems"]), 2)
        self.assertFalse(check_dim(8, -2)["ok"])

    # 拒否系: bool と非 int は TypeError
    def test_bool_and_non_int_raise_type_error(self):
        with self.assertRaises(TypeError):
            check_dim(True, 1)
        with self.assertRaises(TypeError):
            check_dim(8, 2.0)


if __name__ == "__main__":
    unittest.main()
