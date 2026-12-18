import unittest

from neo_power_cap_check import neo_power_cap_check


class NeoPowerCapCheckTest(unittest.TestCase):
    # 正常系: 上限以下は ok、上限超えは問題を返すことを確認する

    def test_within_cap_is_ok(self):
        self.assertEqual(neo_power_cap_check(100.0, 150.0), {"ok": True, "problems": []})

    def test_equal_to_cap_is_ok(self):
        self.assertEqual(neo_power_cap_check(150.0, 150.0), {"ok": True, "problems": []})

    def test_over_cap_reports_problem(self):
        self.assertEqual(
            neo_power_cap_check(200, 150),
            {"ok": False, "problems": ["電力の上限超過"]},
        )

    # 拒否系: 範囲外と型違いを確認する

    def test_rejects_out_of_range(self):
        with self.assertRaises(ValueError):
            neo_power_cap_check(-1.0, 150.0)
        with self.assertRaises(ValueError):
            neo_power_cap_check(100.0, 0.5)
        with self.assertRaises(ValueError):
            neo_power_cap_check(float("nan"), 150.0)

    def test_rejects_bool_and_wrong_types(self):
        with self.assertRaises(TypeError):
            neo_power_cap_check(True, 150.0)
        with self.assertRaises(TypeError):
            neo_power_cap_check(100.0, "150")
