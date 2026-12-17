# neo_model_size_gb_text の試験。ビット数ごとの GB 表示、丸め、型違いと範囲外の拒否を確かめる。標準ライブラリ unittest のみ。ネットワークとファイル I/O は使わない。

import unittest

from neo_model_size_gb_text import model_size_gb_text


# {"責務": {"ModelSizeGbTextTest": "model_size_gb_text の表示と、型違い・範囲外の拒否を確かめる"}, "処理": ["ビット数ごとの GB の表示を確かめる", "小数第1位の切り上げを確かめる", "型違い（bool を含む）と範囲外で例外になることを確かめる"]}
class ModelSizeGbTextTest(unittest.TestCase):
    # 正常: 1.5 GB 相当（4 ビット）が「約 1.5 GB」になる
    def test_four_bits_one_point_five(self):
        self.assertEqual(model_size_gb_text(3221225472, 4), "約 1.5 GB")

    # 正常: 1024 の 3 乗個のパラメータを 8 ビットにすると 1.0 GB になる
    def test_eight_bits_one_gb(self):
        self.assertEqual(model_size_gb_text(1024 ** 3, 8), "約 1.0 GB")

    # 正常: 16 ビットは 2.0 GB になる
    def test_sixteen_bits_two_gb(self):
        self.assertEqual(model_size_gb_text(1024 ** 3, 16), "約 2.0 GB")

    # 正常: 32 ビットは 4.0 GB になる
    def test_thirty_two_bits_four_gb(self):
        self.assertEqual(model_size_gb_text(1024 ** 3, 32), "約 4.0 GB")

    # 正常: 4 ビットで 1024 の 3 乗個は 0.5 GB になる
    def test_four_bits_half_gb(self):
        self.assertEqual(model_size_gb_text(1024 ** 3, 4), "約 0.5 GB")

    # 正常: 小数第1位は .5 を切り上げる（0.25 GB は 0.3 GB）
    def test_half_rounds_up(self):
        self.assertEqual(model_size_gb_text(268435456, 8), "約 0.3 GB")

    # 正常: 70 億パラメータの 4 ビットは約 3.3 GB になる
    def test_seven_billion_four_bits(self):
        self.assertEqual(model_size_gb_text(7000000000, 4), "約 3.3 GB")

    # 正常: 極小のサイズでも「約 0.0 GB」の形で返す
    def test_tiny_size_is_zero_point_zero(self):
        self.assertEqual(model_size_gb_text(1, 4), "約 0.0 GB")

    # 拒否: params が bool の時は TypeError になる
    def test_bool_params_is_rejected(self):
        with self.assertRaises(TypeError):
            model_size_gb_text(True, 8)

    # 拒否: bits が bool の時は TypeError になる
    def test_bool_bits_is_rejected(self):
        with self.assertRaises(TypeError):
            model_size_gb_text(1024, False)

    # 拒否: params が float の時は TypeError になる
    def test_float_params_is_rejected(self):
        with self.assertRaises(TypeError):
            model_size_gb_text(1.5, 8)

    # 拒否: bits が str の時は TypeError になる
    def test_str_bits_is_rejected(self):
        with self.assertRaises(TypeError):
            model_size_gb_text(1024, "8")

    # 拒否: params が 0 の時は ValueError になる
    def test_zero_params_is_rejected(self):
        with self.assertRaises(ValueError):
            model_size_gb_text(0, 8)

    # 拒否: params が負の時は ValueError になる
    def test_negative_params_is_rejected(self):
        with self.assertRaises(ValueError):
            model_size_gb_text(-1, 8)

    # 拒否: 未知のビット数（12）は ValueError になる
    def test_unknown_bits_twelve_is_rejected(self):
        with self.assertRaises(ValueError):
            model_size_gb_text(1024, 12)

    # 拒否: 未知のビット数（2）は ValueError になる
    def test_unknown_bits_two_is_rejected(self):
        with self.assertRaises(ValueError):
            model_size_gb_text(1024, 2)


if __name__ == "__main__":
    unittest.main()
