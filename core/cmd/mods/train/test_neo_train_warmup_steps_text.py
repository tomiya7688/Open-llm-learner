import unittest

from neo_train_warmup_steps_text import neo_train_warmup_steps_text


class NeoTrainWarmupStepsTextTest(unittest.TestCase):
    # 正常系: 0 手と 1 手以上の表示を確認する

    def test_zero_means_no_warmup(self):
        self.assertEqual(neo_train_warmup_steps_text(0), "ウォームアップなし")

    def test_positive_steps(self):
        self.assertEqual(neo_train_warmup_steps_text(500), "ウォームアップ 500 手")

    def test_one_step(self):
        self.assertEqual(neo_train_warmup_steps_text(1), "ウォームアップ 1 手")

    # 異常系: 範囲外と型違いを確認する

    def test_rejects_negative(self):
        with self.assertRaises(ValueError):
            neo_train_warmup_steps_text(-1)

    def test_rejects_float(self):
        with self.assertRaises(TypeError):
            neo_train_warmup_steps_text(10.0)

    def test_rejects_bool(self):
        with self.assertRaises(TypeError):
            neo_train_warmup_steps_text(False)


if __name__ == "__main__":
    unittest.main()
