import unittest

from neo_strata_port_check import neo_strata_port_check


class NeoStrataPortCheckTest(unittest.TestCase):
    # 正常系: 範囲内の代表的な値は ok

    def test_accepts_port_in_range(self):
        self.assertEqual(neo_strata_port_check(8080), {"ok": True, "problems": []})

    # 範囲境界: 1024 と 65535 は ok、その外は範囲外

    def test_range_boundaries(self):
        self.assertTrue(neo_strata_port_check(1024)["ok"])
        self.assertTrue(neo_strata_port_check(65535)["ok"])
        self.assertEqual(neo_strata_port_check(1023)["problems"], ["ポートが範囲外"])
        self.assertEqual(neo_strata_port_check(65536)["problems"], ["ポートが範囲外"])

    # 拒否系: bool と str は TypeError

    def test_rejects_bool_and_wrong_types(self):
        with self.assertRaises(TypeError):
            neo_strata_port_check(True)
        with self.assertRaises(TypeError):
            neo_strata_port_check("8080")


if __name__ == "__main__":
    unittest.main()
