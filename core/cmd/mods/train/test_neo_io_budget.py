# neo_io_budget.required_read_speed の試験。正常・境界・不正な入力を確かめる。標準ライブラリ unittest のみ。ネットワークは使わない。

import unittest

from neo_io_budget import required_read_speed


# {"責務":{"TestRequiredReadSpeed":"required_read_speed の正常・境界・不正な入力を確かめる"},
#  "処理":["正常な換算（バイト毎秒・MB 毎秒）を確かめる","丸めと 0 バイトの境界を確かめる","範囲外・型違いの入力で例外が出ることを確かめる"]}
class TestRequiredReadSpeed(unittest.TestCase):
    # 1,000,000 バイトを 0.5 秒で読むと 2 MB 毎秒
    def test_normal_case(self):
        result = required_read_speed(1_000_000, 0.5)
        self.assertEqual(result["bytes_per_second"], 2_000_000.0)
        self.assertEqual(result["mb_per_second"], 2.0)

    # MB 毎秒は小数第 2 位で四捨五入される
    def test_mb_is_rounded_to_two_decimals(self):
        result = required_read_speed(1_234_567, 1)
        self.assertEqual(result["mb_per_second"], 1.23)

    # 0 バイトなら速度は 0
    def test_zero_bytes(self):
        result = required_read_speed(0, 2)
        self.assertEqual(result, {"bytes_per_second": 0.0, "mb_per_second": 0.0})

    # 整数の秒数も受け付ける
    def test_int_seconds_accepted(self):
        result = required_read_speed(3_000_000, 1)
        self.assertEqual(result["mb_per_second"], 3.0)

    # バイト数が負なら ValueError
    def test_negative_bytes_raises(self):
        with self.assertRaises(ValueError):
            required_read_speed(-1, 1.0)

    # 秒数が 0 以下、NaN なら ValueError
    def test_non_positive_seconds_raises(self):
        with self.assertRaises(ValueError):
            required_read_speed(10, 0)
        with self.assertRaises(ValueError):
            required_read_speed(10, -0.5)
        with self.assertRaises(ValueError):
            required_read_speed(10, float("nan"))

    # バイト数が整数でない、秒数が数でない、bool なら TypeError
    def test_wrong_types_raise_type_error(self):
        with self.assertRaises(TypeError):
            required_read_speed(10.0, 1.0)
        with self.assertRaises(TypeError):
            required_read_speed("10", 1.0)
        with self.assertRaises(TypeError):
            required_read_speed(10, "1")
        with self.assertRaises(TypeError):
            required_read_speed(True, 1.0)
        with self.assertRaises(TypeError):
            required_read_speed(10, True)


if __name__ == "__main__":
    unittest.main()
