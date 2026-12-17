import unittest

from neo_cooldown_check import cooldown_check


class CooldownCheckTest(unittest.TestCase):
    # 正常系: 範囲内の値が ok になることを確認する

    def test_value_in_range_is_ok(self):
        self.assertEqual(cooldown_check(60), {"ok": True, "problems": []})

    def test_zero_means_no_cooldown(self):
        self.assertEqual(cooldown_check(0), {"ok": True, "problems": []})

    # 境界値: 上限 3600 は有効、3601 は無効とする

    def test_upper_boundary(self):
        self.assertTrue(cooldown_check(3600)["ok"])
        self.assertFalse(cooldown_check(3601)["ok"])

    def test_negative_is_a_problem(self):
        result = cooldown_check(-1)
        self.assertFalse(result["ok"])
        self.assertEqual(len(result["problems"]), 1)

    def test_problem_message_names_the_range(self):
        message = cooldown_check(4000)["problems"][0]
        self.assertIn("3600", message)

    def test_large_value_is_a_problem(self):
        self.assertFalse(cooldown_check(10**9)["ok"])

    # 型エラー: bool・float・str を拒否することを確認する

    def test_rejects_bool(self):
        with self.assertRaises(TypeError):
            cooldown_check(True)

    def test_rejects_float_and_str(self):
        with self.assertRaises(TypeError):
            cooldown_check(1.5)
        with self.assertRaises(TypeError):
            cooldown_check("10")


if __name__ == "__main__":
    unittest.main()
