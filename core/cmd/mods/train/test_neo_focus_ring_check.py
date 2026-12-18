import unittest

from neo_focus_ring_check import neo_focus_ring_check


class NeoFocusRingCheckTest(unittest.TestCase):
    # 正常系: 範囲内と境界値を確認する

    def test_in_range_is_ok(self):
        self.assertEqual(neo_focus_ring_check(2), {"ok": True, "problems": []})

    def test_bounds_are_ok(self):
        self.assertTrue(neo_focus_ring_check(1)["ok"])
        self.assertTrue(neo_focus_ring_check(4)["ok"])

    # 異常系: 範囲外は problems で返す

    def test_out_of_range_reports_problem(self):
        expected = {"ok": False, "problems": ["フォーカス枠の幅が範囲外"]}
        self.assertEqual(neo_focus_ring_check(0), expected)
        self.assertEqual(neo_focus_ring_check(5), expected)

    # 拒否系: 型違いを確認する

    def test_rejects_bool_and_wrong_types(self):
        with self.assertRaises(TypeError):
            neo_focus_ring_check(True)
        with self.assertRaises(TypeError):
            neo_focus_ring_check(2.0)


if __name__ == "__main__":
    unittest.main()
