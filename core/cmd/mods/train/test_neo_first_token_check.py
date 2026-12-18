import unittest

from neo_first_token_check import neo_first_token_check


class NeoFirstTokenCheckTest(unittest.TestCase):
    # 正常系: 上限以下なら ok になることを確認する

    def test_within_limit_is_ok(self):
        self.assertEqual(neo_first_token_check(300, 500), {"ok": True, "problems": []})

    # 範囲境界: 上限ちょうどと上限超えを確認する

    def test_exactly_limit_is_ok(self):
        self.assertEqual(neo_first_token_check(500, 500), {"ok": True, "problems": []})

    def test_over_limit_is_slow(self):
        self.assertEqual(
            neo_first_token_check(501, 500),
            {"ok": False, "problems": ["応答が遅い"]},
        )

    def test_zero_ms_is_ok_and_limit_one_is_minimum(self):
        self.assertEqual(neo_first_token_check(0, 1), {"ok": True, "problems": []})

    # 拒否系: 範囲外と型違いを確認する

    def test_rejects_negative_value_and_small_limit(self):
        with self.assertRaises(ValueError):
            neo_first_token_check(-1, 500)
        with self.assertRaises(ValueError):
            neo_first_token_check(100, 0)

    def test_rejects_bool_and_float(self):
        with self.assertRaises(TypeError):
            neo_first_token_check(True, 500)
        with self.assertRaises(TypeError):
            neo_first_token_check(100, 500.0)


if __name__ == "__main__":
    unittest.main()
