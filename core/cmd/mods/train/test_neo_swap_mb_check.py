import unittest

from neo_swap_mb_check import check_swap_mb


class CheckSwapMbTest(unittest.TestCase):
    # 正常系: 表示の形と 3 桁区切りを確認する

    def test_shows_swap_in_mb(self):
        self.assertEqual(check_swap_mb(512), {"ok": True, "problems": [], "text": "スワップ 512 MB"})

    def test_thousands_are_separated(self):
        self.assertEqual(check_swap_mb(1234)["text"], "スワップ 1,234 MB")
        self.assertEqual(check_swap_mb(1234567)["text"], "スワップ 1,234,567 MB")

    # 境界値: 0 は有効な値、負は問題として扱う

    def test_zero_is_valid(self):
        self.assertEqual(check_swap_mb(0), {"ok": True, "problems": [], "text": "スワップ 0 MB"})

    def test_negative_returns_problem_and_empty_text(self):
        result = check_swap_mb(-1)
        self.assertFalse(result["ok"])
        self.assertEqual(len(result["problems"]), 1)
        self.assertEqual(result["text"], "")

    def test_large_negative_returns_problem(self):
        result = check_swap_mb(-4096)
        self.assertFalse(result["ok"])
        self.assertEqual(result["text"], "")

    # 型エラー: float・bool・None は TypeError にする

    def test_float_is_type_error(self):
        with self.assertRaises(TypeError):
            check_swap_mb(512.0)

    def test_bool_is_type_error(self):
        with self.assertRaises(TypeError):
            check_swap_mb(True)

    def test_none_is_type_error(self):
        with self.assertRaises(TypeError):
            check_swap_mb(None)


if __name__ == "__main__":
    unittest.main()
