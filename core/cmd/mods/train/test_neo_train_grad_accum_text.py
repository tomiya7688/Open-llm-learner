import unittest

from neo_train_grad_accum_text import neo_train_grad_accum_text


class NeoTrainGradAccumTextTest(unittest.TestCase):
    # 正常系: 積み上げ回数の表示を確認する

    def test_one_step(self):
        self.assertEqual(neo_train_grad_accum_text(1), "1 回分を積み上げ")

    def test_many_steps(self):
        self.assertEqual(neo_train_grad_accum_text(8), "8 回分を積み上げ")

    # 異常系: 型違いと範囲外を確認する

    def test_rejects_zero(self):
        with self.assertRaises(ValueError):
            neo_train_grad_accum_text(0)

    def test_rejects_negative(self):
        with self.assertRaises(ValueError):
            neo_train_grad_accum_text(-2)

    def test_rejects_float(self):
        with self.assertRaises(TypeError):
            neo_train_grad_accum_text(2.0)

    def test_rejects_bool(self):
        with self.assertRaises(TypeError):
            neo_train_grad_accum_text(True)


if __name__ == "__main__":
    unittest.main()
