# bits_per_byte の試験（Issue #136 の一部）。既知の値と不正入力の拒否を確かめる。
# 外部への通信・ファイルの読み書きは行わない。
# {"責務":{"module":"bits_per_byte の換算結果と不正入力の拒否を試験する"},
#  "処理":["既知の値で換算結果を確かめる","ゼロ除算・負の損失・NaN の拒否を確かめる"],
#  "補足":"試験は unittest で実行する: cd core/cmd/mods/train && python3 -m unittest test_bits_per_byte -q"}
import math
import unittest

from bits_per_byte import bits_per_byte


# {"責務":{"BitsPerByteTest":"bits_per_byte の換算と入力検査を試験する"},
#  "処理":["既知の値の換算を確かめる","不正な入力が ValueError になることを確かめる"],
#  "補足":"各試験は独立していて、外部状態を使わない"}
class BitsPerByteTest(unittest.TestCase):
    # 損失が ln2 でトークン数とバイト数が等しい時、1 バイト当たり 1 ビットになる
    def test_known_value_is_one(self):
        self.assertAlmostEqual(bits_per_byte(math.log(2), 100, 100), 1.0)

    # 総バイト数が 0 の時はゼロ除算になるため ValueError にする
    def test_zero_bytes_raises(self):
        with self.assertRaises(ValueError):
            bits_per_byte(1.0, 0, 10)

    # 総トークン数が 0 以下の時は無意味な値になるため ValueError にする
    def test_zero_tokens_raises(self):
        with self.assertRaises(ValueError):
            bits_per_byte(1.0, 10, 0)

    # 負の損失は交差エントロピーとしてあり得ないため ValueError にする
    def test_negative_loss_raises(self):
        with self.assertRaises(ValueError):
            bits_per_byte(-0.5, 10, 10)

    # NaN の損失は値として扱えないため ValueError にする
    def test_nan_loss_raises(self):
        with self.assertRaises(ValueError):
            bits_per_byte(float("nan"), 10, 10)


if __name__ == "__main__":
    unittest.main()
