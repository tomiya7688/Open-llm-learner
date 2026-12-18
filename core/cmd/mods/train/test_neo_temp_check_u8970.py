import unittest

from neo_temp_check_u8970 import neo_temp_check_u8970


class NeoTempCheckU8970Test(unittest.TestCase):
    # 正常系: 85 度未満は ok、85 度以上は「温度が高い」になることを確認する

    def test_below_limit_is_ok(self):
        self.assertEqual(neo_temp_check_u8970(60.5), {"ok": True, "problems": []})
        self.assertEqual(neo_temp_check_u8970(0), {"ok": True, "problems": []})

    def test_at_or_above_limit_is_problem(self):
        self.assertEqual(neo_temp_check_u8970(90.0), {"ok": False, "problems": ["温度が高い"]})

    # 範囲境界: 84.9 は ok、85.0 は問題になることを確認する

    def test_boundary_at_85(self):
        self.assertEqual(neo_temp_check_u8970(84.9), {"ok": True, "problems": []})
        self.assertEqual(neo_temp_check_u8970(85.0), {"ok": False, "problems": ["温度が高い"]})
        self.assertEqual(neo_temp_check_u8970(85), {"ok": False, "problems": ["温度が高い"]})

    # 拒否系: 有限でない値は ValueError、型違い（bool・文字列を含む）は TypeError になることを確認する

    def test_rejects_nonfinite(self):
        with self.assertRaises(ValueError):
            neo_temp_check_u8970(float("nan"))
        with self.assertRaises(ValueError):
            neo_temp_check_u8970(float("inf"))

    def test_rejects_bool_and_wrong_types(self):
        with self.assertRaises(TypeError):
            neo_temp_check_u8970(True)
        with self.assertRaises(TypeError):
            neo_temp_check_u8970("60")
        with self.assertRaises(TypeError):
            neo_temp_check_u8970(None)


if __name__ == "__main__":
    unittest.main()
