import unittest

from neo_train_warmup_steps_check import neo_train_warmup_steps_check


class NeoTrainWarmupStepsCheckTest(unittest.TestCase):
    # 正常系: ウォームアップが総手数未満なら ok を確認する

    def test_warmup_less_than_total_is_ok(self):
        self.assertEqual(
            neo_train_warmup_steps_check(10, 100), {"ok": True, "problems": []}
        )

    def test_zero_warmup_is_ok(self):
        self.assertEqual(
            neo_train_warmup_steps_check(0, 1), {"ok": True, "problems": []}
        )

    # 異常系: 総手数以上は problems に入ることを確認する

    def test_warmup_equal_total_is_not_ok(self):
        result = neo_train_warmup_steps_check(100, 100)
        self.assertFalse(result["ok"])
        self.assertEqual(len(result["problems"]), 1)

    def test_warmup_greater_than_total_is_not_ok(self):
        result = neo_train_warmup_steps_check(120, 100)
        self.assertFalse(result["ok"])
        self.assertEqual(len(result["problems"]), 1)

    def test_rejects_negative_warmup(self):
        with self.assertRaises(ValueError):
            neo_train_warmup_steps_check(-1, 100)

    def test_rejects_zero_total(self):
        with self.assertRaises(ValueError):
            neo_train_warmup_steps_check(0, 0)

    def test_rejects_float_warmup(self):
        with self.assertRaises(TypeError):
            neo_train_warmup_steps_check(1.0, 100)

    def test_rejects_bool_total(self):
        with self.assertRaises(TypeError):
            neo_train_warmup_steps_check(0, True)


if __name__ == "__main__":
    unittest.main()
