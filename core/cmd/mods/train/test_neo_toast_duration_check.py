import unittest

from neo_toast_duration_check import neo_toast_duration_check


class NeoToastDurationCheckTest(unittest.TestCase):
    # 正常系: 範囲内と境界値を確認する

    def test_in_range_is_ok(self):
        self.assertEqual(neo_toast_duration_check(5.0), {"ok": True, "problems": []})

    def test_bounds_are_ok(self):
        self.assertTrue(neo_toast_duration_check(1.0)["ok"])
        self.assertTrue(neo_toast_duration_check(10.0)["ok"])

    # 異常系: 範囲外は problems で返す

    def test_out_of_range_reports_problem(self):
        expected = {"ok": False, "problems": ["表示時間の範囲外"]}
        self.assertEqual(neo_toast_duration_check(0.9), expected)
        self.assertEqual(neo_toast_duration_check(10.1), expected)

    # 拒否系: 型違いを確認する

    def test_rejects_bool_and_wrong_types(self):
        with self.assertRaises(TypeError):
            neo_toast_duration_check(True)
        with self.assertRaises(TypeError):
            neo_toast_duration_check("3")


if __name__ == "__main__":
    unittest.main()
