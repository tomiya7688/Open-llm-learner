import unittest

from neo_keep_bytes_check import neo_keep_bytes_check


class NeoKeepBytesCheckTest(unittest.TestCase):
    # 正常系: 範囲内の値は ok になり、problems が空であることを確認する

    def test_accepts_value_inside_range(self):
        self.assertEqual(neo_keep_bytes_check(50.0), {"ok": True, "problems": []})

    def test_accepts_integer_value(self):
        self.assertTrue(neo_keep_bytes_check(20)["ok"])

    # 境界値: 下限と上限ちょうどは有効、そのわずか外は無効であることを確認する

    def test_accepts_both_bounds(self):
        self.assertTrue(neo_keep_bytes_check(0.1)["ok"])
        self.assertTrue(neo_keep_bytes_check(10000.0)["ok"])

    def test_rejects_just_outside_bounds(self):
        low = neo_keep_bytes_check(0.09)
        high = neo_keep_bytes_check(10000.01)
        self.assertFalse(low["ok"])
        self.assertFalse(high["ok"])
        self.assertEqual(len(low["problems"]), 1)
        self.assertEqual(len(high["problems"]), 1)

    # 値の問題: NaN と無限大は problems に入り、例外にはならないことを確認する

    def test_nan_and_infinity_become_problems(self):
        for value in (float("nan"), float("inf")):
            result = neo_keep_bytes_check(value)
            self.assertFalse(result["ok"])
            self.assertEqual(len(result["problems"]), 1)

    def test_problem_text_is_japanese(self):
        result = neo_keep_bytes_check(-1.0)
        self.assertIn("0.1〜10000 GB", result["problems"][0])

    # 型エラー: bool と文字列、None は TypeError になることを確認する

    def test_bool_raises_type_error(self):
        with self.assertRaises(TypeError):
            neo_keep_bytes_check(True)

    def test_string_and_none_raise_type_error(self):
        with self.assertRaises(TypeError):
            neo_keep_bytes_check("10")
        with self.assertRaises(TypeError):
            neo_keep_bytes_check(None)


if __name__ == "__main__":
    unittest.main()
