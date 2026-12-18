import unittest

from neo_overfit_gap_check import neo_overfit_gap_check


class NeoOverfitGapCheckTest(unittest.TestCase):
    # 正常系: 差が 0.5 未満なら問題なし、0.5 以上なら過学習の疑いを確認する

    def test_small_gap_is_ok(self):
        self.assertEqual(neo_overfit_gap_check(1.0, 1.2), {"ok": True, "problems": []})

    def test_gap_just_below_threshold_is_ok(self):
        self.assertEqual(neo_overfit_gap_check(0.7, 1.19), {"ok": True, "problems": []})

    def test_gap_exactly_threshold_is_flagged(self):
        self.assertEqual(
            neo_overfit_gap_check(1.0, 1.5),
            {"ok": False, "problems": ["過学習の疑い"]},
        )

    def test_large_gap_is_flagged(self):
        self.assertEqual(
            neo_overfit_gap_check(2.0, 4.0),
            {"ok": False, "problems": ["過学習の疑い"]},
        )

    def test_negative_gap_is_ok(self):
        self.assertEqual(neo_overfit_gap_check(3.0, 1.0), {"ok": True, "problems": []})

    def test_equal_losses_are_ok(self):
        self.assertEqual(neo_overfit_gap_check(0.5, 0.5), {"ok": True, "problems": []})

    def test_int_arguments_are_ok(self):
        self.assertEqual(neo_overfit_gap_check(1, 1), {"ok": True, "problems": []})

    def test_result_has_ok_and_problems_keys(self):
        result = neo_overfit_gap_check(1.0, 1.0)
        self.assertEqual(set(result.keys()), {"ok", "problems"})

    # 異常系: 型違いと有限でない値を確認する

    def test_rejects_string_train_loss(self):
        with self.assertRaises(TypeError):
            neo_overfit_gap_check("1.0", 1.0)

    def test_rejects_none_val_loss(self):
        with self.assertRaises(TypeError):
            neo_overfit_gap_check(1.0, None)

    def test_rejects_bool_train_loss(self):
        with self.assertRaises(TypeError):
            neo_overfit_gap_check(True, 1.0)

    def test_rejects_bool_val_loss(self):
        with self.assertRaises(TypeError):
            neo_overfit_gap_check(1.0, False)

    def test_rejects_list_argument(self):
        with self.assertRaises(TypeError):
            neo_overfit_gap_check([1.0], 1.0)

    def test_rejects_nan_train_loss(self):
        with self.assertRaises(ValueError):
            neo_overfit_gap_check(float("nan"), 1.0)

    def test_rejects_infinite_val_loss(self):
        with self.assertRaises(ValueError):
            neo_overfit_gap_check(1.0, float("inf"))

    def test_rejects_negative_infinite_train_loss(self):
        with self.assertRaises(ValueError):
            neo_overfit_gap_check(float("-inf"), 1.0)


if __name__ == "__main__":
    unittest.main()
