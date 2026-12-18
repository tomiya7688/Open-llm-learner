import unittest

from neo_temp_check import neo_temp_check


class NeoTempCheckTest(unittest.TestCase):
    # 正常系: 85 未満は ok、85 以上は高温になることを確認する

    def test_below_limit_is_ok(self):
        self.assertEqual(neo_temp_check(84.9), {"ok": True, "problems": []})
        self.assertEqual(neo_temp_check(-40), {"ok": True, "problems": []})

    def test_at_or_above_limit_reports_high_temp(self):
        self.assertEqual(neo_temp_check(85.0), {"ok": False, "problems": ["高温"]})
        self.assertEqual(neo_temp_check(90), {"ok": False, "problems": ["高温"]})

    # 拒否系: 型違いと有限でない値を確認する

    def test_rejects_bool_and_wrong_types(self):
        with self.assertRaises(TypeError):
            neo_temp_check(True)
        with self.assertRaises(TypeError):
            neo_temp_check("80")

    def test_rejects_nonfinite(self):
        with self.assertRaises(ValueError):
            neo_temp_check(float("nan"))
        with self.assertRaises(ValueError):
            neo_temp_check(float("inf"))
