import unittest

from neo_temperature_check_u8446 import check_temperature


class TestCheckTemperature(unittest.TestCase):
    # 正常系: 範囲内の値は ok になる

    def test_下限0_0は_ok(self):
        self.assertEqual(check_temperature(0.0), {"ok": True, "problems": []})

    def test_上限2_0は_ok(self):
        self.assertEqual(check_temperature(2.0), {"ok": True, "problems": []})

    def test_中央1_0は_ok(self):
        self.assertTrue(check_temperature(1.0)["ok"])

    def test_0_7は_ok(self):
        self.assertTrue(check_temperature(0.7)["ok"])

    def test_int_の1は_ok(self):
        self.assertTrue(check_temperature(1)["ok"])

    def test_int_の0は_ok(self):
        self.assertTrue(check_temperature(0)["ok"])

    def test_int_の2は_ok(self):
        self.assertTrue(check_temperature(2)["ok"])

    def test_1_99999は_ok(self):
        self.assertTrue(check_temperature(1.99999)["ok"])

    # 異常系: 範囲外・型違い・非有限値の扱い

    def test_負の値は_problems_に入る(self):
        result = check_temperature(-0.1)
        self.assertFalse(result["ok"])
        self.assertEqual(len(result["problems"]), 1)

    def test_2_0を超えると_problems_に入る(self):
        result = check_temperature(2.1)
        self.assertFalse(result["ok"])

    def test_NaNは_problems_に入る(self):
        self.assertFalse(check_temperature(float("nan"))["ok"])

    def test_無限大は_problems_に入る(self):
        self.assertFalse(check_temperature(float("inf"))["ok"])

    def test_bool_は_TypeError(self):
        with self.assertRaises(TypeError):
            check_temperature(True)

    def test_文字列は_TypeError(self):
        with self.assertRaises(TypeError):
            check_temperature("1.0")

    def test_None_は_TypeError(self):
        with self.assertRaises(TypeError):
            check_temperature(None)

    def test_リストは_TypeError(self):
        with self.assertRaises(TypeError):
            check_temperature([1.0])


if __name__ == "__main__":
    unittest.main()
