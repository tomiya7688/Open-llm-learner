import unittest

from neo_train_epoch_check import neo_train_epoch_check


class NeoTrainEpochCheckTest(unittest.TestCase):
    # 正常系: 範囲内（境界を含む）は ok

    def test_bounds_are_ok(self):
        for value in (0, 1, 10000):
            with self.subTest(value=value):
                self.assertEqual(neo_train_epoch_check(value), {"ok": True, "problems": []})

    # 範囲外: problems に入り ok は false

    def test_out_of_range_is_reported(self):
        for value in (-1, 10001):
            with self.subTest(value=value):
                result = neo_train_epoch_check(value)
                self.assertFalse(result["ok"])
                self.assertEqual(len(result["problems"]), 1)

    # 拒否系: 型違い（bool を含む）は TypeError

    def test_rejects_bool_and_float(self):
        for value in (True, 1.5):
            with self.subTest(value=value):
                with self.assertRaises(TypeError):
                    neo_train_epoch_check(value)


if __name__ == "__main__":
    unittest.main()
