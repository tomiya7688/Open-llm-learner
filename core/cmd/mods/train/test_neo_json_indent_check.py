# neo_json_indent_check の試験。範囲内・境界・範囲外・型違い（bool を含む）を確かめる。標準ライブラリ unittest のみ。ネットワークは使わない。

import unittest

from neo_json_indent_check import neo_json_indent_check


# {"責務":{"NeoJsonIndentCheckTest":"インデント幅の範囲判定と型の拒否を確かめる"},
#  "処理":["1 から 8 までが ok になることを確かめる","0 と 9 以上が problems 付きで失敗することを確かめる","bool・str・float が TypeError になることを確かめる"]}
class NeoJsonIndentCheckTest(unittest.TestCase):
    # 正常: 下限 1 は ok
    def test_lower_bound_is_ok(self):
        self.assertEqual(neo_json_indent_check(1), {"ok": True, "problems": []})

    # 正常: 上限 8 は ok
    def test_upper_bound_is_ok(self):
        self.assertEqual(neo_json_indent_check(8), {"ok": True, "problems": []})

    # 正常: 中間の 2 は ok
    def test_two_spaces_is_ok(self):
        self.assertTrue(neo_json_indent_check(2)["ok"])

    # 正常: 中間の 4 は ok
    def test_four_spaces_is_ok(self):
        self.assertTrue(neo_json_indent_check(4)["ok"])

    # 正常: 5 は ok
    def test_five_is_ok(self):
        self.assertTrue(neo_json_indent_check(5)["ok"])

    # 正常: 6 は ok
    def test_six_is_ok(self):
        self.assertTrue(neo_json_indent_check(6)["ok"])

    # 正常: 7 は ok
    def test_seven_is_ok(self):
        self.assertTrue(neo_json_indent_check(7)["ok"])

    # 正常: 問題なしの結果は problems が空
    def test_ok_result_has_empty_problems(self):
        self.assertEqual(neo_json_indent_check(3)["problems"], [])

    # 異常: 0 は範囲外で問題が一件
    def test_zero_is_out_of_range(self):
        self.assertEqual(neo_json_indent_check(0), {"ok": False, "problems": ["インデント幅が範囲外"]})

    # 異常: 9 は範囲外
    def test_nine_is_out_of_range(self):
        self.assertFalse(neo_json_indent_check(9)["ok"])

    # 異常: 負の値は範囲外
    def test_negative_is_out_of_range(self):
        self.assertFalse(neo_json_indent_check(-1)["ok"])

    # 異常: 大きな値は範囲外
    def test_large_value_is_out_of_range(self):
        self.assertFalse(neo_json_indent_check(100)["ok"])

    # 拒否: bool は TypeError
    def test_bool_is_type_error(self):
        with self.assertRaises(TypeError):
            neo_json_indent_check(True)

    # 拒否: str は TypeError
    def test_str_is_type_error(self):
        with self.assertRaises(TypeError):
            neo_json_indent_check("4")

    # 拒否: float は TypeError
    def test_float_is_type_error(self):
        with self.assertRaises(TypeError):
            neo_json_indent_check(4.0)

    # 拒否: None は TypeError
    def test_none_is_type_error(self):
        with self.assertRaises(TypeError):
            neo_json_indent_check(None)


if __name__ == "__main__":
    unittest.main()
