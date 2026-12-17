import unittest

from neo_max_tokens_check import check_max_tokens


class CheckMaxTokensTest(unittest.TestCase):
    # 正常系: 最大トークン数が文脈長以下なら問題がないことを確認する

    def test_within_context_is_ok(self):
        self.assertEqual(
            check_max_tokens(512, 4096), {"ok": True, "problems": []}
        )

    def test_equal_to_context_is_ok(self):
        self.assertTrue(check_max_tokens(4096, 4096)["ok"])

    # 境界値と値エラー: 文脈超過と範囲外を problems に入れる

    def test_exceeding_context_is_problem(self):
        result = check_max_tokens(4097, 4096)
        self.assertFalse(result["ok"])
        self.assertIn("文脈長 4096 を超えています", result["problems"][0])

    def test_out_of_range_max_tokens_is_problem(self):
        zero = check_max_tokens(0, 4096)
        large = check_max_tokens(131073, 200000)
        self.assertFalse(zero["ok"])
        self.assertIn("1 以上", zero["problems"][0])
        self.assertFalse(large["ok"])
        self.assertIn("131072 以下", large["problems"][0])

    def test_context_below_one_raises_value_error(self):
        with self.assertRaises(ValueError):
            check_max_tokens(1, 0)

    # 拒否系: 型違い（bool を含む）は TypeError にする

    def test_rejects_bool_and_float(self):
        with self.assertRaises(TypeError):
            check_max_tokens(True, 4096)
        with self.assertRaises(TypeError):
            check_max_tokens(128, 4096.0)


if __name__ == "__main__":
    unittest.main()
