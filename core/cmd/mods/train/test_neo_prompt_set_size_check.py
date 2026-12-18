import unittest

from neo_prompt_set_size_check import neo_prompt_set_size_check


# 正常系と異常系の試験をまとめる
class NeoPromptSetSizeCheckTest(unittest.TestCase):
    # 件数が最小件数と同じなら ok になる
    def test_equal_is_ok(self):
        self.assertEqual(neo_prompt_set_size_check(3, 3), {"ok": True, "problems": []})

    # 件数が最小件数より多ければ ok になる
    def test_more_is_ok(self):
        self.assertTrue(neo_prompt_set_size_check(10, 3)["ok"])

    # 件数が 0 でも最小件数が 0 相当なら使えない（最小は 1 以上）
    def test_zero_count_below_minimum_one(self):
        result = neo_prompt_set_size_check(0, 1)
        self.assertFalse(result["ok"])

    # 件数が最小件数に届かない場合は problems に理由が入る
    def test_below_minimum_reports_problem(self):
        result = neo_prompt_set_size_check(2, 5)
        self.assertFalse(result["ok"])
        self.assertEqual(len(result["problems"]), 1)

    # 最小件数 1 で件数 1 なら ok になる
    def test_minimum_one_ok(self):
        self.assertTrue(neo_prompt_set_size_check(1, 1)["ok"])

    # 大きな件数でも判定できる
    def test_large_count_ok(self):
        self.assertTrue(neo_prompt_set_size_check(100000, 1)["ok"])

    # 結果は ok と problems のキーを持つ
    def test_result_has_keys(self):
        result = neo_prompt_set_size_check(4, 2)
        self.assertEqual(set(result.keys()), {"ok", "problems"})

    # 未満のときの problems は文字列の一覧になる
    def test_problems_are_strings(self):
        result = neo_prompt_set_size_check(0, 2)
        self.assertTrue(all(isinstance(p, str) for p in result["problems"]))

    # 件数が文字列なら TypeError
    def test_count_str_raises_type_error(self):
        with self.assertRaises(TypeError):
            neo_prompt_set_size_check("3", 1)

    # 件数が bool なら TypeError
    def test_count_bool_raises_type_error(self):
        with self.assertRaises(TypeError):
            neo_prompt_set_size_check(True, 1)

    # 最小件数が float なら TypeError
    def test_min_float_raises_type_error(self):
        with self.assertRaises(TypeError):
            neo_prompt_set_size_check(3, 1.0)

    # 最小件数が bool なら TypeError
    def test_min_bool_raises_type_error(self):
        with self.assertRaises(TypeError):
            neo_prompt_set_size_check(3, False)

    # 件数が None なら TypeError
    def test_count_none_raises_type_error(self):
        with self.assertRaises(TypeError):
            neo_prompt_set_size_check(None, 1)

    # 件数が負なら ValueError
    def test_negative_count_raises_value_error(self):
        with self.assertRaises(ValueError):
            neo_prompt_set_size_check(-1, 1)

    # 最小件数が 0 なら ValueError
    def test_min_zero_raises_value_error(self):
        with self.assertRaises(ValueError):
            neo_prompt_set_size_check(3, 0)

    # 最小件数が負なら ValueError
    def test_min_negative_raises_value_error(self):
        with self.assertRaises(ValueError):
            neo_prompt_set_size_check(3, -2)

    # 件数が list なら TypeError
    def test_count_list_raises_type_error(self):
        with self.assertRaises(TypeError):
            neo_prompt_set_size_check([1, 2], 1)


if __name__ == "__main__":
    unittest.main()
