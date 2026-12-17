import unittest

from neo_temp_celsius_check import check_temp_celsius


class CheckTempCelsiusTest(unittest.TestCase):
    # 正常系: 通常の温度と段階の表示を確認する

    def test_normal_temperature(self):
        self.assertEqual(
            check_temp_celsius(25.0),
            {"ok": True, "problems": [], "level": "正常"},
        )

    def test_int_is_accepted(self):
        self.assertEqual(check_temp_celsius(60)["level"], "正常")

    # 境界値: 段階の切り替わりと範囲の両端を確認する

    def test_level_boundaries(self):
        self.assertEqual(check_temp_celsius(69.9)["level"], "正常")
        self.assertEqual(check_temp_celsius(70.0)["level"], "注意")
        self.assertEqual(check_temp_celsius(84.9)["level"], "注意")
        self.assertEqual(check_temp_celsius(85.0)["level"], "危険")

    def test_range_ends_are_inclusive(self):
        low = check_temp_celsius(-50.0)
        high = check_temp_celsius(150.0)
        self.assertTrue(low["ok"])
        self.assertTrue(high["ok"])
        self.assertEqual(high["level"], "危険")

    # 値エラー系: 範囲外と非有限は problems で返し、level を空にする

    def test_out_of_range_returns_problems(self):
        for value in (-50.1, 150.1):
            result = check_temp_celsius(value)
            self.assertFalse(result["ok"])
            self.assertEqual(result["level"], "")
            self.assertEqual(len(result["problems"]), 1)

    def test_nonfinite_returns_problems(self):
        for value in (float("nan"), float("inf")):
            result = check_temp_celsius(value)
            self.assertFalse(result["ok"])
            self.assertEqual(result["level"], "")

    def test_negative_temperature_is_normal(self):
        self.assertEqual(check_temp_celsius(-10.0)["level"], "正常")

    def test_problem_message_shows_range(self):
        message = check_temp_celsius(200.0)["problems"][0]
        self.assertIn("-50.0", message)
        self.assertIn("150.0", message)

    # 型エラー系: 数値以外（bool を含む）は TypeError にする

    def test_rejects_wrong_types(self):
        for value in ("70", None, True):
            with self.assertRaises(TypeError):
                check_temp_celsius(value)

    def test_rejects_false_too(self):
        with self.assertRaises(TypeError):
            check_temp_celsius(False)


if __name__ == "__main__":
    unittest.main()
