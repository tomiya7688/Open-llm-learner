# neo_throughput_est の試験。標準ライブラリの unittest だけを使う。
# {"責務":{"module":"通常の見積もり、丸め、境界値、不正な型と範囲を試験する"}}
import unittest

from neo_throughput_est import tokens_per_second_upper


class TokensPerSecondUpperTest(unittest.TestCase):
    # {"責務":{"TokensPerSecondUpperTest":"tokens_per_second_upper の見積もりと拒否する入力を試験する"}}

    # 試験名: 帯域を 1 トークンあたりの量で割った値を返す
    def test_divides_bandwidth_by_bytes_per_token(self):
        self.assertEqual(tokens_per_second_upper(4, 1000.0), 250.0)

    # 試験名: 結果は小数第 2 位に丸める
    def test_rounds_to_two_decimals(self):
        self.assertEqual(tokens_per_second_upper(3, 10.0), 3.33)
        self.assertEqual(tokens_per_second_upper(3, 20.0), 6.67)

    # 試験名: 1 バイトあたりの量と整数の帯域でも計算できる
    def test_int_bandwidth_and_one_byte(self):
        self.assertEqual(tokens_per_second_upper(1, 7), 7.0)

    # 試験名: 帯域がとても小さいと 0.0 に丸まる
    def test_very_small_bandwidth_rounds_to_zero(self):
        self.assertEqual(tokens_per_second_upper(10, 0.001), 0.0)

    # 試験名: bytes_per_token が 0 以下は ValueError になる
    def test_bytes_per_token_below_one_raises_value_error(self):
        for bad in [0, -1]:
            with self.subTest(bytes_per_token=bad):
                with self.assertRaises(ValueError):
                    tokens_per_second_upper(bad, 100.0)

    # 試験名: 帯域が 0 以下・NaN・無限大は ValueError になる
    def test_bandwidth_not_positive_or_finite_raises_value_error(self):
        for bad in [0, 0.0, -5.0, float("nan"), float("inf")]:
            with self.subTest(bandwidth=bad):
                with self.assertRaises(ValueError):
                    tokens_per_second_upper(4, bad)

    # 試験名: bytes_per_token が int でない・bool は TypeError になる
    def test_bytes_per_token_wrong_type_raises_type_error(self):
        for bad in [2.0, "4", None, True]:
            with self.subTest(bytes_per_token=bad):
                with self.assertRaises(TypeError):
                    tokens_per_second_upper(bad, 100.0)

    # 試験名: 帯域が数でない・bool は TypeError になる
    def test_bandwidth_wrong_type_raises_type_error(self):
        for bad in ["100", None, True]:
            with self.subTest(bandwidth=bad):
                with self.assertRaises(TypeError):
                    tokens_per_second_upper(4, bad)
