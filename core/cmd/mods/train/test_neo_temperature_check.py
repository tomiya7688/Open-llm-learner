import unittest

from neo_temperature_check import check_temperature


class CheckTemperatureTest(unittest.TestCase):
    # 正常系: 代表的な温度が ok になることを確認する

    def test_typical_values_are_ok(self):
        self.assertEqual(check_temperature(0.7), {"ok": True, "problems": []})
        self.assertEqual(check_temperature(1), {"ok": True, "problems": []})

    # 境界値: 0.0 と 2.0 は含み、その外は問題にする

    def test_boundaries_are_inclusive(self):
        self.assertTrue(check_temperature(0.0)["ok"])
        self.assertTrue(check_temperature(2.0)["ok"])

    def test_outside_range_is_problem(self):
        below = check_temperature(-0.1)
        above = check_temperature(2.5)
        self.assertFalse(below["ok"])
        self.assertFalse(above["ok"])
        self.assertIn("2.5", above["problems"][0])
        self.assertIn("0.0 以上", below["problems"][0])

    def test_nan_and_inf_are_problems(self):
        nan_result = check_temperature(float("nan"))
        inf_result = check_temperature(float("inf"))
        self.assertFalse(nan_result["ok"])
        self.assertFalse(inf_result["ok"])
        self.assertIn("有限", inf_result["problems"][0])

    # 拒否系: bool と文字列は TypeError にする

    def test_rejects_bool(self):
        with self.assertRaises(TypeError):
            check_temperature(True)

    def test_rejects_string(self):
        with self.assertRaises(TypeError):
            check_temperature("0.7")


if __name__ == "__main__":
    unittest.main()
