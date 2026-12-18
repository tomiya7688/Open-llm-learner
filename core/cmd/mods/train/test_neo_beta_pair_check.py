import unittest

from neo_beta_pair_check import beta_pair_check


class BetaPairCheckTest(unittest.TestCase):
    # 正常系: 範囲内の組は ok になることを確認する

    def test_in_range_is_ok(self):
        self.assertEqual(beta_pair_check([0.9, 0.999]), {"ok": True, "problems": []})

    # 範囲境界: 0 は含み、1 は含まないことを確認する

    def test_boundaries(self):
        self.assertTrue(beta_pair_check([0.0, 0.0])["ok"])
        self.assertFalse(beta_pair_check([0.9, 1.0])["ok"])
        self.assertFalse(beta_pair_check([-0.1, 0.5])["ok"])

    def test_out_of_range_reports_problem(self):
        self.assertEqual(
            beta_pair_check([0.9, 1.2]),
            {"ok": False, "problems": ["ベータが範囲外"]},
        )

    # 件数と型のエラー: 件数違い（ValueError）と型違い（TypeError）を確認する

    def test_wrong_count_raises_value_error(self):
        with self.assertRaises(ValueError):
            beta_pair_check([0.9])
        with self.assertRaises(ValueError):
            beta_pair_check([0.9, 0.99, 0.5])

    def test_rejects_bool_and_wrong_types(self):
        with self.assertRaises(TypeError):
            beta_pair_check((0.9, 0.99))
        with self.assertRaises(TypeError):
            beta_pair_check([True, 0.5])
        with self.assertRaises(TypeError):
            beta_pair_check([0.9, "0.99"])


if __name__ == "__main__":
    unittest.main()
