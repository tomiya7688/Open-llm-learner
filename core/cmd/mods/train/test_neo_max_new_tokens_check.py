import unittest

from neo_max_new_tokens_check import neo_max_new_tokens_check


class NeoMaxNewTokensCheckTest(unittest.TestCase):
    # 正常系: 上限以下は ok になることを確認する

    def test_accepts_value_at_or_below_limit(self):
        self.assertEqual(neo_max_new_tokens_check(10, 10), {"ok": True, "problems": []})
        self.assertEqual(neo_max_new_tokens_check(1, 100), {"ok": True, "problems": []})

    # 拒否系: 上限超過は problems に載ることを確認する

    def test_reports_value_over_limit(self):
        self.assertEqual(
            neo_max_new_tokens_check(11, 10),
            {"ok": False, "problems": ["生成長が上限超過"]},
        )

    def test_rejects_values_below_one(self):
        with self.assertRaises(ValueError):
            neo_max_new_tokens_check(0, 10)
        with self.assertRaises(ValueError):
            neo_max_new_tokens_check(5, 0)

    def test_rejects_bool_and_wrong_types(self):
        with self.assertRaises(TypeError):
            neo_max_new_tokens_check(True, 10)
        with self.assertRaises(TypeError):
            neo_max_new_tokens_check(5, 10.0)


if __name__ == "__main__":
    unittest.main()
