import unittest

from neo_chat_context_fill_check import neo_chat_context_fill_check


class TestNeoChatContextFillCheck(unittest.TestCase):
    # 正常系: 上限以下なら ok、超えたら問題を入れる
    def test_below_cap_is_ok(self):
        self.assertEqual(neo_chat_context_fill_check(0.5, 0.9), {"ok": True, "problems": []})

    def test_over_cap_reports_problem(self):
        self.assertEqual(
            neo_chat_context_fill_check(0.95, 0.9),
            {"ok": False, "problems": ["文脈がほぼ満杯"]},
        )

    # 境界: 上限ちょうどは ok、両端の 0 と 1 も受け付ける
    def test_equal_cap_is_ok(self):
        self.assertTrue(neo_chat_context_fill_check(0.9, 0.9)["ok"])

    def test_zero_ratio_zero_cap_is_ok(self):
        self.assertTrue(neo_chat_context_fill_check(0.0, 0.0)["ok"])

    def test_one_ratio_one_cap_is_ok(self):
        self.assertTrue(neo_chat_context_fill_check(1.0, 1.0)["ok"])

    def test_one_ratio_with_lower_cap_fails(self):
        self.assertFalse(neo_chat_context_fill_check(1.0, 0.99)["ok"])

    def test_out_of_range_ratio_rejected(self):
        with self.assertRaises(ValueError):
            neo_chat_context_fill_check(1.01, 0.9)

    def test_negative_cap_rejected(self):
        with self.assertRaises(ValueError):
            neo_chat_context_fill_check(0.5, -0.1)

    def test_nan_rejected(self):
        with self.assertRaises(ValueError):
            neo_chat_context_fill_check(float("nan"), 0.9)

    # 型エラー: int や bool は TypeError
    def test_int_ratio_rejected(self):
        with self.assertRaises(TypeError):
            neo_chat_context_fill_check(1, 0.9)

    def test_bool_cap_rejected(self):
        with self.assertRaises(TypeError):
            neo_chat_context_fill_check(0.5, True)

    def test_str_ratio_rejected(self):
        with self.assertRaises(TypeError):
            neo_chat_context_fill_check("0.5", 0.9)


if __name__ == "__main__":
    unittest.main()
