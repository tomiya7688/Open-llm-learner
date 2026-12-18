import unittest

from neo_chat_context_used_check import neo_chat_context_used_check


class TestNeoChatContextUsedCheck(unittest.TestCase):
    # 正常系: 使用量が上限以下なら ok
    def test_within_limit_is_ok(self):
        self.assertEqual(neo_chat_context_used_check(10, 100), {"ok": True, "problems": []})

    # 境界: 使用量と上限が等しければ ok
    def test_equal_to_limit_is_ok(self):
        self.assertTrue(neo_chat_context_used_check(100, 100)["ok"])

    # 範囲外: 使用量が上限を超えると problems に入る
    def test_over_limit_has_problem(self):
        self.assertEqual(
            neo_chat_context_used_check(101, 100),
            {"ok": False, "problems": ["使った文脈が上限を超えています"]},
        )

    # 範囲外: 使用量が負、上限が 1 未満は ValueError
    def test_invalid_range_raises_value_error(self):
        with self.assertRaises(ValueError):
            neo_chat_context_used_check(-1, 10)
        with self.assertRaises(ValueError):
            neo_chat_context_used_check(0, 0)

    # 型違い: float・bool は TypeError
    def test_float_and_bool_raise_type_error(self):
        with self.assertRaises(TypeError):
            neo_chat_context_used_check(1, 10.0)
        with self.assertRaises(TypeError):
            neo_chat_context_used_check(False, 10)


if __name__ == "__main__":
    unittest.main()
