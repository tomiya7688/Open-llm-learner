import unittest

from neo_chat_tokens_per_sec_check import neo_chat_tokens_per_sec_check


class TestNeoChatTokensPerSecCheck(unittest.TestCase):
    # 正常系: 下限以上なら ok、未満なら「生成が遅い」
    def test_fast_enough_is_ok(self):
        self.assertEqual(neo_chat_tokens_per_sec_check(30.0, 10.0), {"ok": True, "problems": []})

    def test_too_slow_has_problem(self):
        self.assertEqual(
            neo_chat_tokens_per_sec_check(5.0, 10.0),
            {"ok": False, "problems": ["生成が遅い"]},
        )

    # 境界: 下限ちょうどは ok。0 同士も ok
    def test_boundary_equal_is_ok(self):
        self.assertTrue(neo_chat_tokens_per_sec_check(10.0, 10.0)["ok"])
        self.assertTrue(neo_chat_tokens_per_sec_check(0.0, 0.0)["ok"])

    # 境界: int の値も数値として扱う
    def test_int_values(self):
        self.assertTrue(neo_chat_tokens_per_sec_check(8, 4)["ok"])

    # 境界: NaN と負は ValueError
    def test_nan_and_negative_raise_value_error(self):
        with self.assertRaises(ValueError):
            neo_chat_tokens_per_sec_check(float("nan"), 1.0)
        with self.assertRaises(ValueError):
            neo_chat_tokens_per_sec_check(1.0, -1.0)

    # 型エラー: str・None・bool は TypeError
    def test_type_errors(self):
        with self.assertRaises(TypeError):
            neo_chat_tokens_per_sec_check("10", 1.0)
        with self.assertRaises(TypeError):
            neo_chat_tokens_per_sec_check(1.0, None)
        with self.assertRaises(TypeError):
            neo_chat_tokens_per_sec_check(True, 1.0)


if __name__ == "__main__":
    unittest.main()
