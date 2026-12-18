import unittest

from neo_train_grad_accum_check import neo_train_grad_accum_check


class NeoTrainGradAccumCheckTest(unittest.TestCase):
    # 正常系: 範囲内（境界を含む）は ok

    def test_bounds_are_ok(self):
        for value in (1, 8, 1024):
            with self.subTest(value=value):
                self.assertEqual(neo_train_grad_accum_check(value), {"ok": True, "problems": []})

    # 範囲外: problems に入り ok は false

    def test_out_of_range_is_reported(self):
        for value in (0, 1025):
            with self.subTest(value=value):
                result = neo_train_grad_accum_check(value)
                self.assertFalse(result["ok"])
                self.assertEqual(len(result["problems"]), 1)

    # 拒否系: bool は int として扱わず TypeError

    def test_rejects_bool(self):
        with self.assertRaises(TypeError):
            neo_train_grad_accum_check(False)


if __name__ == "__main__":
    unittest.main()
