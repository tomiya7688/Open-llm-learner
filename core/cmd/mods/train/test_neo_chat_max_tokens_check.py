import unittest

from neo_chat_max_tokens_check import neo_chat_max_tokens_check


class NeoChatMaxTokensCheckTest(unittest.TestCase):
    # 正常系: 上限より小さい生成の上限は ok になる

    def test_below_limit_is_ok(self):
        self.assertEqual(
            neo_chat_max_tokens_check(512, 4096), {"ok": True, "problems": []}
        )

    # 境界値: 上限と同じ値は ok、1 超えは問題になる

    def test_equal_to_limit_is_ok(self):
        self.assertEqual(
            neo_chat_max_tokens_check(4096, 4096), {"ok": True, "problems": []}
        )

    def test_one_over_limit_is_not_ok(self):
        result = neo_chat_max_tokens_check(4097, 4096)
        self.assertFalse(result["ok"])
        self.assertEqual(result["problems"], ["生成の上限が大きすぎる"])

    def test_minimum_values_are_ok(self):
        self.assertTrue(neo_chat_max_tokens_check(1, 1)["ok"])

    # 下限違反は ValueError

    def test_zero_max_tokens_raises(self):
        with self.assertRaises(ValueError):
            neo_chat_max_tokens_check(0, 10)

    def test_zero_limit_raises(self):
        with self.assertRaises(ValueError):
            neo_chat_max_tokens_check(5, 0)

    # 型エラー: float・str・bool は TypeError

    def test_type_error_for_max_tokens(self):
        with self.assertRaises(TypeError):
            neo_chat_max_tokens_check(1.5, 10)
        with self.assertRaises(TypeError):
            neo_chat_max_tokens_check(True, 10)

    def test_type_error_for_limit(self):
        with self.assertRaises(TypeError):
            neo_chat_max_tokens_check(5, "10")
        with self.assertRaises(TypeError):
            neo_chat_max_tokens_check(5, False)


if __name__ == "__main__":
    unittest.main()
