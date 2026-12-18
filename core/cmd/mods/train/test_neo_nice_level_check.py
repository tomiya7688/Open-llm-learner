import unittest

from neo_nice_level_check import neo_nice_level_check


class NeoNiceLevelCheckTest(unittest.TestCase):
    # 正常系: 範囲内の境界値は ok になることを確認する

    def test_accepts_range_boundaries(self):
        self.assertEqual(neo_nice_level_check(-20), {"ok": True, "problems": []})
        self.assertEqual(neo_nice_level_check(0), {"ok": True, "problems": []})
        self.assertEqual(neo_nice_level_check(19), {"ok": True, "problems": []})

    # 拒否系: 範囲外は problems に載ることを確認する

    def test_reports_out_of_range(self):
        self.assertEqual(
            neo_nice_level_check(-21), {"ok": False, "problems": ["優先度の範囲外"]}
        )
        self.assertEqual(
            neo_nice_level_check(20), {"ok": False, "problems": ["優先度の範囲外"]}
        )

    def test_rejects_bool_and_wrong_types(self):
        with self.assertRaises(TypeError):
            neo_nice_level_check(True)
        with self.assertRaises(TypeError):
            neo_nice_level_check(5.0)


if __name__ == "__main__":
    unittest.main()
