import unittest

from neo_port_range_check import neo_port_range_check


OK = {"ok": True, "problems": []}
NG = {"ok": False, "problems": ["ポートが範囲外"]}


class NeoPortRangeCheckTest(unittest.TestCase):
    # 正常系: 範囲の下端・上端と内側の値を確認する

    def test_lower_bound_is_ok(self):
        self.assertEqual(neo_port_range_check(1024), OK)

    def test_upper_bound_is_ok(self):
        self.assertEqual(neo_port_range_check(65535), OK)

    def test_typical_port_is_ok(self):
        self.assertEqual(neo_port_range_check(8080), OK)

    def test_just_above_lower_bound_is_ok(self):
        self.assertEqual(neo_port_range_check(1025), OK)

    def test_just_below_upper_bound_is_ok(self):
        self.assertEqual(neo_port_range_check(65534), OK)

    def test_low_four_digit_port_is_ok(self):
        self.assertEqual(neo_port_range_check(2000), OK)

    def test_five_digit_port_is_ok(self):
        self.assertEqual(neo_port_range_check(30000), OK)

    def test_mid_range_port_is_ok(self):
        self.assertEqual(neo_port_range_check(50000), OK)

    # 拒否系: 範囲外と型違いを確認する

    def test_just_below_lower_bound_is_ng(self):
        self.assertEqual(neo_port_range_check(1023), NG)

    def test_just_above_upper_bound_is_ng(self):
        self.assertEqual(neo_port_range_check(65536), NG)

    def test_zero_is_ng(self):
        self.assertEqual(neo_port_range_check(0), NG)

    def test_negative_is_ng(self):
        self.assertEqual(neo_port_range_check(-1), NG)

    def test_well_known_port_is_ng(self):
        self.assertEqual(neo_port_range_check(80), NG)

    def test_https_port_is_ng(self):
        self.assertEqual(neo_port_range_check(443), NG)

    def test_rejects_true(self):
        with self.assertRaises(TypeError):
            neo_port_range_check(True)

    def test_rejects_str(self):
        with self.assertRaises(TypeError):
            neo_port_range_check("8080")

    def test_rejects_float(self):
        with self.assertRaises(TypeError):
            neo_port_range_check(8080.0)

    def test_rejects_none(self):
        with self.assertRaises(TypeError):
            neo_port_range_check(None)


if __name__ == "__main__":
    unittest.main()
