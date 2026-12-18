import unittest

from neo_chat_ttft_ms_check import neo_chat_ttft_ms_check


class TestNeoChatTtftMsCheck(unittest.TestCase):
    # 正常系: 範囲内の時間は ok
    def test_in_range_is_ok(self):
        self.assertEqual(neo_chat_ttft_ms_check(800), {"ok": True, "problems": []})

    # 境界: 0 と 120000 は ok
    def test_boundaries_are_ok(self):
        self.assertTrue(neo_chat_ttft_ms_check(0)["ok"])
        self.assertTrue(neo_chat_ttft_ms_check(120000)["ok"])

    # 範囲外: 上限を超えると problems に入る
    def test_over_limit_has_problem(self):
        self.assertEqual(
            neo_chat_ttft_ms_check(120001),
            {"ok": False, "problems": ["最初の応答までの時間が上限を超えています"]},
        )

    # 負の値は ValueError
    def test_negative_raises_value_error(self):
        with self.assertRaises(ValueError):
            neo_chat_ttft_ms_check(-1)

    # 型違い: float と bool は TypeError
    def test_float_and_bool_raise_type_error(self):
        with self.assertRaises(TypeError):
            neo_chat_ttft_ms_check(1.0)
        with self.assertRaises(TypeError):
            neo_chat_ttft_ms_check(False)


if __name__ == "__main__":
    unittest.main()
