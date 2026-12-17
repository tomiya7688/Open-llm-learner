import unittest

from neo_seed_check import check_seed


class CheckSeedTest(unittest.TestCase):
    # 正常系: 範囲内の種は ok になることを確認する

    def test_accepts_seed_in_range(self):
        result = check_seed(42)
        self.assertTrue(result["ok"])
        self.assertEqual(result["problems"], [])

    # 境界値: 0 と 4294967295 は含み、その外側は問題にする

    def test_boundary_values(self):
        self.assertTrue(check_seed(0)["ok"])
        self.assertTrue(check_seed(4294967295)["ok"])
        self.assertFalse(check_seed(-1)["ok"])
        self.assertFalse(check_seed(4294967296)["ok"])

    def test_out_of_range_reports_problem_text(self):
        result = check_seed(-5)
        self.assertFalse(result["ok"])
        self.assertEqual(len(result["problems"]), 1)
        self.assertIn("-5", result["problems"][0])

    # 型エラー: int 以外と bool を拒否する

    def test_rejects_float_and_string(self):
        for seed in (1.0, "1"):
            with self.assertRaises(TypeError):
                check_seed(seed)

    def test_rejects_bool(self):
        with self.assertRaises(TypeError):
            check_seed(True)

    def test_none_is_type_error(self):
        with self.assertRaises(TypeError):
            check_seed(None)


if __name__ == "__main__":
    unittest.main()
