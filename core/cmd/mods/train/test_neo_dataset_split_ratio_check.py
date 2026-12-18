import unittest

from neo_dataset_split_ratio_check import neo_dataset_split_ratio_check


class NeoDatasetSplitRatioCheckTest(unittest.TestCase):
    # 正常系: 合計が 1.0 の割合は ok になることを確認する

    def test_sum_of_one_is_ok(self):
        self.assertEqual(
            neo_dataset_split_ratio_check(0.8, 0.1, 0.1),
            {"ok": True, "problems": []},
        )
        self.assertEqual(
            neo_dataset_split_ratio_check(1, 0, 0),
            {"ok": True, "problems": []},
        )

    # 境界: 許容差 1e-6 の内と外を確かめる

    def test_tolerance_boundary(self):
        # 合計 1.0 + 5e-7 は許容差の内
        self.assertTrue(
            neo_dataset_split_ratio_check(0.8, 0.1, 0.1 + 5e-7)["ok"]
        )
        # 合計 1.0 + 1e-5 は許容差の外
        self.assertEqual(
            neo_dataset_split_ratio_check(0.8, 0.1, 0.1 + 1e-5),
            {"ok": False, "problems": ["割合の合計が 1 でない"]},
        )

    # 範囲外: 合計が 1 でなければ problems に理由が入ることを確認する

    def test_wrong_sum_reports_problem(self):
        self.assertEqual(
            neo_dataset_split_ratio_check(0.5, 0.2, 0.2),
            {"ok": False, "problems": ["割合の合計が 1 でない"]},
        )

    # 範囲外: 負または有限でない値は ValueError になることを確認する

    def test_negative_or_nonfinite_raises_value_error(self):
        with self.assertRaises(ValueError):
            neo_dataset_split_ratio_check(-0.5, 1.0, 0.5)
        with self.assertRaises(ValueError):
            neo_dataset_split_ratio_check(float("nan"), 0.5, 0.5)
        with self.assertRaises(ValueError):
            neo_dataset_split_ratio_check(float("inf"), 0.0, 0.0)

    # 型違い: 数値以外（bool を含む）は TypeError になることを確認する

    def test_wrong_type_raises_type_error(self):
        with self.assertRaises(TypeError):
            neo_dataset_split_ratio_check("0.8", 0.1, 0.1)
        with self.assertRaises(TypeError):
            neo_dataset_split_ratio_check(0.8, None, 0.1)
        with self.assertRaises(TypeError):
            neo_dataset_split_ratio_check(True, 0.0, 0.0)


if __name__ == "__main__":
    unittest.main()
