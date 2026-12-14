# star_tools（U2406）の試験。等級差と明るさの比の換算、往復の一致、不正入力の拒否を確かめる。
# {"責務":{"module":"star_tools の換算と不正入力の拒否を unittest で確かめる"},
#  "処理":["等級差 5 が比 100 になることを確かめる","等級差 0 が比 1 になることを確かめる","比と等級差の往復の一致を確かめる","不正な比・等級（0 以下、非数、bool、inf、nan）の拒否を確かめる"],
#  "引数":{},"戻り値":{},"副作用":{"ファイル":"なし","ネットワーク":"なし"}}
import math
import unittest

from star_tools import brightness_ratio, flux_ratio_from_mags, magnitude_diff

# 往復の一致の許容誤差
_TOL = 1e-9


# {"責務":{"StarToolsTest":"star_tools の換算と不正入力の拒否を試験する"},
#  "処理":["各試験メソッドで換算の結果と例外を確かめる"],
#  "引数":{},"戻り値":{},"副作用":{"ファイル":"なし","ネットワーク":"なし"}}
class StarToolsTest(unittest.TestCase):

    # {"責務":{"test_five_mag_diff_is_ratio_100":"等級差 5 が明るさ比 100 になることを確かめる"},
    #  "処理":["brightness_ratio(0, 5) が 100 に一致することを確かめる","flux_ratio_from_mags(0, 5) も 100 に一致することを確かめる"],
    #  "引数":{},"戻り値":"なし（試験の成否のみ）","副作用":{"ファイル":"なし","ネットワーク":"なし"}}
    def test_five_mag_diff_is_ratio_100(self):
        self.assertAlmostEqual(brightness_ratio(0, 5), 100.0, delta=_TOL)
        self.assertAlmostEqual(flux_ratio_from_mags(0, 5), 100.0, delta=_TOL)

    # {"責務":{"test_zero_mag_diff_is_ratio_1":"等級差 0 が明るさ比 1 になることを確かめる"},
    #  "処理":["brightness_ratio(7.25, 7.25) が 1 に一致することを確かめる"],
    #  "引数":{},"戻り値":"なし（試験の成否のみ）","副作用":{"ファイル":"なし","ネットワーク":"なし"}}
    def test_zero_mag_diff_is_ratio_1(self):
        self.assertAlmostEqual(brightness_ratio(7.25, 7.25), 1.0, delta=_TOL)
        self.assertAlmostEqual(magnitude_diff(1.0), 0.0, delta=_TOL)

    # {"責務":{"test_magnitude_diff_sign_and_value":"比 100 の等級差が −5 になり、符号の約束（m1 − m2）どおりであることを確かめる"},
    #  "処理":["magnitude_diff(100) が −5 に一致することを確かめる","brightness_ratio(a, b) の等級差が a − b に一致することを確かめる"],
    #  "引数":{},"戻り値":"なし（試験の成否のみ）","副作用":{"ファイル":"なし","ネットワーク":"なし"}}
    def test_magnitude_diff_sign_and_value(self):
        self.assertAlmostEqual(magnitude_diff(100.0), -5.0, delta=_TOL)
        self.assertAlmostEqual(magnitude_diff(brightness_ratio(2.0, 6.5)), 2.0 - 6.5, delta=_TOL)

    # {"責務":{"test_round_trip_ratio_to_mag_and_back":"比から等級差を求め、もう一度比に戻すと元の比に一致することを確かめる"},
    #  "処理":["代表的な比について magnitude_diff を求める","brightness_ratio(magnitude_diff(r), 0) が r に一致することを確かめる"],
    #  "引数":{},"戻り値":"なし（試験の成否のみ）","副作用":{"ファイル":"なし","ネットワーク":"なし"}}
    def test_round_trip_ratio_to_mag_and_back(self):
        for r in (0.001, 0.1, 0.5, 1.0, 2.0, 37.5, 100.0, 12345.0):
            with self.subTest(ratio=r):
                back = brightness_ratio(magnitude_diff(r), 0.0)
                self.assertLessEqual(abs(back - r), _TOL * max(1.0, r))

    # {"責務":{"test_round_trip_mag_to_ratio_and_back":"等級差から比を求め、もう一度等級差に戻すと元の等級差に一致することを確かめる"},
    #  "処理":["代表的な等級の組について brightness_ratio を求める","magnitude_diff でもとの等級差 a − b に戻ることを確かめる"],
    #  "引数":{},"戻り値":"なし（試験の成否のみ）","副作用":{"ファイル":"なし","ネットワーク":"なし"}}
    def test_round_trip_mag_to_ratio_and_back(self):
        pairs = ((0.0, 5.0), (-1.46, 4.2), (3.3, 3.3), (10.0, -2.0), (1.0, 20.0))
        for a, b in pairs:
            with self.subTest(m1=a, m2=b):
                back = magnitude_diff(brightness_ratio(a, b))
                self.assertLessEqual(abs(back - (a - b)), _TOL)

    # {"責務":{"test_rejects_non_positive_ratio":"比が 0 以下の時に ValueError になることを確かめる"},
    #  "処理":["0、負の値で magnitude_diff を呼び ValueError を確かめる"],
    #  "引数":{},"戻り値":"なし（試験の成否のみ）","副作用":{"ファイル":"なし","ネットワーク":"なし"}}
    def test_rejects_non_positive_ratio(self):
        for bad in (0, 0.0, -1, -0.5):
            with self.subTest(ratio=bad):
                with self.assertRaises(ValueError):
                    magnitude_diff(bad)

    # {"責務":{"test_rejects_invalid_inputs":"非数・bool・inf・nan の入力が ValueError になることを確かめる"},
    #  "処理":["文字列・None・bool・inf・nan を各関数に渡して ValueError を確かめる"],
    #  "引数":{},"戻り値":"なし（試験の成否のみ）","副作用":{"ファイル":"なし","ネットワーク":"なし"}}
    def test_rejects_invalid_inputs(self):
        bad_values = ("5", None, True, False, math.inf, -math.inf, math.nan)
        for bad in bad_values:
            with self.subTest(value=bad):
                with self.assertRaises(ValueError):
                    brightness_ratio(bad, 0.0)
                with self.assertRaises(ValueError):
                    brightness_ratio(0.0, bad)
                with self.assertRaises(ValueError):
                    flux_ratio_from_mags(bad, 0.0)
                with self.assertRaises(ValueError):
                    magnitude_diff(bad)

    # {"責務":{"test_rejects_non_finite_ratio":"比が inf や nan の時に ValueError になることを確かめる"},
    #  "処理":["inf・−inf・nan を magnitude_diff に渡して ValueError を確かめる"],
    #  "引数":{},"戻り値":"なし（試験の成否のみ）","副作用":{"ファイル":"なし","ネットワーク":"なし"}}
    def test_rejects_non_finite_ratio(self):
        for bad in (math.inf, -math.inf, math.nan):
            with self.subTest(ratio=bad):
                with self.assertRaises(ValueError):
                    magnitude_diff(bad)

    # {"責務":{"test_rejects_overflow":"等級差が大きすぎて結果が有限にならない時に ValueError になることを確かめる"},
    #  "処理":["極端な等級差で brightness_ratio を呼び ValueError を確かめる"],
    #  "引数":{},"戻り値":"なし（試験の成否のみ）","副作用":{"ファイル":"なし","ネットワーク":"なし"}}
    def test_rejects_overflow(self):
        with self.assertRaises(ValueError):
            brightness_ratio(-1e6, 1e6)


if __name__ == "__main__":
    unittest.main()
