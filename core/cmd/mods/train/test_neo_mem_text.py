# neo_mem_text の試験。標準ライブラリの unittest だけを使う。
# {"責務":{"module":"各単位の表記・繰り上げ・末尾の .0 の省略・不正な型と負の値を試験する"}}
import unittest

from neo_mem_text import format_bytes


class FormatBytesTest(unittest.TestCase):
    # {"責務":{"FormatBytesTest":"format_bytes の表記結果と拒否する入力を試験する"}}

    # 試験名: 1000 未満の値は B の整数で表す
    def test_small_values_are_bytes(self):
        self.assertEqual(format_bytes(0), "0B")
        self.assertEqual(format_bytes(999), "999B")

    # 試験名: 小数 1 桁で KB・MB・GB を表す
    def test_units_with_one_decimal(self):
        self.assertEqual(format_bytes(1500), "1.5KB")
        self.assertEqual(format_bytes(1234567), "1.2MB")
        self.assertEqual(format_bytes(2500000000), "2.5GB")

    # 試験名: ちょうどの単位は末尾の .0 を省く
    def test_exact_units_drop_trailing_zero(self):
        self.assertEqual(format_bytes(1000), "1KB")
        self.assertEqual(format_bytes(1000000), "1MB")

    # 試験名: 四捨五入で 1000 になる時は次の単位へ繰り上げる
    def test_rounding_carries_to_next_unit(self):
        self.assertEqual(format_bytes(999950), "1MB")

    # 試験名: GB を超える値も GB で表す
    def test_beyond_gb_stays_in_gb(self):
        self.assertEqual(format_bytes(5000 * 10**9), "5000GB")

    # 試験名: 負の値は ValueError になる
    def test_negative_raises_value_error(self):
        with self.assertRaises(ValueError):
            format_bytes(-1)

    # 試験名: bool と float は TypeError になる
    def test_bool_and_float_raise_type_error(self):
        with self.assertRaises(TypeError):
            format_bytes(True)
        with self.assertRaises(TypeError):
            format_bytes(1.5)


if __name__ == "__main__":
    unittest.main()
