# tanmono_count（U4618）の試験。標準ライブラリの unittest だけを使う。
# {"責務":{"module":"反物から取れる着物の数の計算と、拒否する入力を試験する"}}
import unittest

from tanmono_count import kimono_count


class KimonoCountTest(unittest.TestCase):
    # {"責務":{"KimonoCountTest":"kimono_count の計算結果と拒否する入力を試験する"}}

    # 試験名: 反物の長さを一着の長さで割り、切り捨てる
    def test_divide_and_floor(self):
        self.assertEqual(kimono_count(1200, 300), 4)
        # 1199 ÷ 300 は 3.99… で、端の長さは数えず 3 になる
        self.assertEqual(kimono_count(1199, 300), 3)
        self.assertEqual(kimono_count(299, 300), 0)

    # 反物の長さが 0 の時は 0 を返す
    def test_zero_length_gives_zero(self):
        self.assertEqual(kimono_count(0, 300), 0)

    # 戻り値は整数で返す
    def test_returns_int(self):
        self.assertIsInstance(kimono_count(1200, 300), int)

    # 一着の長さが 0 以下の時は拒否する
    def test_rejects_non_positive_per_kimono(self):
        with self.assertRaises(ValueError):
            kimono_count(1200, 0)
        with self.assertRaises(ValueError):
            kimono_count(1200, -300)

    # 反物の長さが負、数値でない、または真偽値の時は拒否する
    def test_rejects_bad_tanmono_length(self):
        with self.assertRaises(ValueError):
            kimono_count(-1, 300)
        with self.assertRaises(ValueError):
            kimono_count("1200", 300)
        with self.assertRaises(ValueError):
            kimono_count(True, 300)
        with self.assertRaises(ValueError):
            kimono_count(float("nan"), 300)


if __name__ == "__main__":
    unittest.main()
