import unittest

from neo_top_p_range_check import neo_top_p_range_check


class NeoTopPRangeCheckTest(unittest.TestCase):
    # 正常系: 範囲内の値は ok になることを確認する

    def test_accepts_values_inside_range(self):
        self.assertEqual(neo_top_p_range_check(0.5), {"ok": True, "problems": []})
        self.assertEqual(neo_top_p_range_check(1.0), {"ok": True, "problems": []})
        self.assertEqual(neo_top_p_range_check(1), {"ok": True, "problems": []})

    # 拒否系: 範囲外は problems に載ることを確認する

    def test_rejects_values_outside_range(self):
        for value in (0.0, -0.1, 1.01, float("nan"), float("inf")):
            with self.subTest(value=value):
                self.assertEqual(
                    neo_top_p_range_check(value),
                    {"ok": False, "problems": ["top_p の範囲外"]},
                )

    def test_rejects_bool_and_wrong_types(self):
        with self.assertRaises(TypeError):
            neo_top_p_range_check(True)
        with self.assertRaises(TypeError):
            neo_top_p_range_check("0.5")


if __name__ == "__main__":
    unittest.main()
