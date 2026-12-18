import unittest

from neo_seed_range_check import neo_seed_range_check


# 正常系と異常系の試験をまとめる
class NeoSeedRangeCheckTest(unittest.TestCase):
    # 0 は範囲内で ok になる
    def test_zero_is_ok(self):
        self.assertEqual(neo_seed_range_check(0), {"ok": True, "problems": []})

    # 上限 4294967295 は範囲内で ok になる
    def test_upper_bound_is_ok(self):
        self.assertTrue(neo_seed_range_check(4294967295)["ok"])

    # 上限の一つ手前は ok になる
    def test_below_upper_bound_is_ok(self):
        self.assertTrue(neo_seed_range_check(4294967294)["ok"])

    # 1 は ok になる
    def test_one_is_ok(self):
        self.assertTrue(neo_seed_range_check(1)["ok"])

    # 中間の値は ok になる
    def test_middle_is_ok(self):
        self.assertTrue(neo_seed_range_check(42)["ok"])

    # 範囲内の結果は problems が空になる
    def test_ok_has_empty_problems(self):
        self.assertEqual(neo_seed_range_check(7)["problems"], [])

    # 上限を一つ超えると ok が False になる
    def test_above_upper_bound_not_ok(self):
        self.assertFalse(neo_seed_range_check(4294967296)["ok"])

    # 範囲外のときは problems に一件入る
    def test_out_of_range_reports_one_problem(self):
        self.assertEqual(len(neo_seed_range_check(-1)["problems"]), 1)

    # 結果は ok と problems のキーを持つ
    def test_result_has_keys(self):
        self.assertEqual(set(neo_seed_range_check(5).keys()), {"ok", "problems"})

    # 負の値は ok が False になる
    def test_negative_not_ok(self):
        self.assertFalse(neo_seed_range_check(-5)["ok"])

    # seed が float なら TypeError
    def test_float_raises_type_error(self):
        with self.assertRaises(TypeError):
            neo_seed_range_check(1.0)

    # seed が str なら TypeError
    def test_str_raises_type_error(self):
        with self.assertRaises(TypeError):
            neo_seed_range_check("1")

    # seed が bool なら TypeError
    def test_bool_raises_type_error(self):
        with self.assertRaises(TypeError):
            neo_seed_range_check(False)

    # seed が None なら TypeError
    def test_none_raises_type_error(self):
        with self.assertRaises(TypeError):
            neo_seed_range_check(None)

    # seed が list なら TypeError
    def test_list_raises_type_error(self):
        with self.assertRaises(TypeError):
            neo_seed_range_check([0])

    # seed が bytes なら TypeError
    def test_bytes_raises_type_error(self):
        with self.assertRaises(TypeError):
            neo_seed_range_check(b"1")

    # seed が complex なら TypeError
    def test_complex_raises_type_error(self):
        with self.assertRaises(TypeError):
            neo_seed_range_check(1j)

    # seed が dict なら TypeError
    def test_dict_raises_type_error(self):
        with self.assertRaises(TypeError):
            neo_seed_range_check({"seed": 1})


if __name__ == "__main__":
    unittest.main()
