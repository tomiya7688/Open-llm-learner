import unittest

from neo_grad_clip_check import neo_grad_clip_check


class NeoGradClipCheckTest(unittest.TestCase):
    # 正常系: 正の値は ok になり、切る値を note に入れることを確認する

    def test_positive_value_is_ok_with_note(self):
        self.assertEqual(
            neo_grad_clip_check(1.0),
            {"ok": True, "problems": [], "note": "勾配ノルムを 1 で切る"},
        )

    def test_fractional_value_is_shown_without_trailing_zeros(self):
        self.assertEqual(neo_grad_clip_check(0.5)["note"], "勾配ノルムを 0.5 で切る")

    # 境界値: 0 はクリップなしとして ok になり、note に「クリップなし」を入れることを確認する

    def test_zero_means_no_clip(self):
        result = neo_grad_clip_check(0)
        self.assertEqual(result, {"ok": True, "problems": [], "note": "クリップなし"})

    def test_zero_float_also_means_no_clip(self):
        self.assertEqual(neo_grad_clip_check(0.0)["note"], "クリップなし")

    # 値の問題: 負の値、NaN、無限大は problems に入り、note は空文字になることを確認する

    def test_negative_value_is_a_problem(self):
        result = neo_grad_clip_check(-0.1)
        self.assertFalse(result["ok"])
        self.assertEqual(result["note"], "")
        self.assertIn("0 以上", result["problems"][0])

    def test_nan_and_infinity_are_problems(self):
        for value in (float("nan"), float("inf")):
            result = neo_grad_clip_check(value)
            self.assertFalse(result["ok"])
            self.assertEqual(len(result["problems"]), 1)

    # 型エラー: bool と文字列は TypeError になることを確認する

    def test_bool_and_string_raise_type_error(self):
        with self.assertRaises(TypeError):
            neo_grad_clip_check(True)
        with self.assertRaises(TypeError):
            neo_grad_clip_check("1.0")


if __name__ == "__main__":
    unittest.main()
