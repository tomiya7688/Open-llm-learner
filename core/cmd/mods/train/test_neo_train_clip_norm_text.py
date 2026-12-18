import unittest

from neo_train_clip_norm_text import neo_train_clip_norm_text


class NeoTrainClipNormTextTest(unittest.TestCase):
    # 正常系: 小数点以下 1 桁の表示を確認する

    def test_one_point_zero(self):
        self.assertEqual(neo_train_clip_norm_text(1.0), "切り取り 1.0")

    def test_keeps_one_decimal(self):
        self.assertEqual(neo_train_clip_norm_text(0.5), "切り取り 0.5")

    def test_upper_range_value(self):
        self.assertEqual(neo_train_clip_norm_text(10.0), "切り取り 10.0")

    # 異常系: 0 以下・非有限は ValueError、型違いは TypeError を確認する

    def test_rejects_zero(self):
        with self.assertRaises(ValueError):
            neo_train_clip_norm_text(0.0)

    def test_rejects_negative(self):
        with self.assertRaises(ValueError):
            neo_train_clip_norm_text(-0.1)

    def test_rejects_nan(self):
        with self.assertRaises(ValueError):
            neo_train_clip_norm_text(float("nan"))

    def test_rejects_infinity(self):
        with self.assertRaises(ValueError):
            neo_train_clip_norm_text(float("inf"))

    def test_rejects_int(self):
        with self.assertRaises(TypeError):
            neo_train_clip_norm_text(1)

    def test_rejects_bool(self):
        with self.assertRaises(TypeError):
            neo_train_clip_norm_text(True)


if __name__ == "__main__":
    unittest.main()
