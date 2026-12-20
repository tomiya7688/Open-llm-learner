# format_file_size_ja の試験。正常系・境界値・型と負数の例外を確かめる。
# {"責務":{"module":"file_size_ja.format_file_size_ja の表記と例外を unittest で固定する"},
#  "処理":["0 と 1024 未満の B 表記を確かめる","KB・MB・GB の境界と小数の扱いを確かめる","四捨五入で単位が繰り上がる境界を確かめる","型違い・負数の例外を確かめる"]}
import unittest

from file_size_ja import format_file_size_ja


# 表記の正常系・境界・例外を検査するテストケースの集まり。
# {"責務":{"FormatFileSizeJaTest":"format_file_size_ja の戻り値と例外を検査する"}}
class FormatFileSizeJaTest(unittest.TestCase):

    # 0 と 1023 はバイト単位の整数で表す
    def test_bytes_range(self):
        self.assertEqual(format_file_size_ja(0), "0 B")
        self.assertEqual(format_file_size_ja(1023), "1023 B")

    # 1024 ちょうどは 1 KB と表す
    def test_exact_kilobyte(self):
        self.assertEqual(format_file_size_ja(1024), "1 KB")

    # 1536 は 1.5 KB になり、小数の 0 は付けない
    def test_fraction_kept_and_trailing_zero_dropped(self):
        self.assertEqual(format_file_size_ja(1536), "1.5 KB")
        self.assertEqual(format_file_size_ja(2048), "2 KB")

    # 1 MB、1.5 MB、1 GB の代表値を確かめる
    def test_mega_and_giga(self):
        self.assertEqual(format_file_size_ja(1024 * 1024), "1 MB")
        self.assertEqual(format_file_size_ja(int(1.5 * 1024 * 1024)), "1.5 MB")
        self.assertEqual(format_file_size_ja(1024 ** 3), "1 GB")

    # 1 KB 未満の端（1023 B）と 1 KB の間で単位が切り替わることを確かめる
    def test_boundary_between_bytes_and_kilobytes(self):
        self.assertEqual(format_file_size_ja(1023), "1023 B")
        self.assertEqual(format_file_size_ja(1024), "1 KB")

    # 1048575 は小数第 1 位で 1024.0 KB に繰り上がるため、1 MB と表す
    def test_rounding_carries_to_next_unit(self):
        self.assertEqual(format_file_size_ja(1024 * 1024 - 1), "1 MB")

    # 1023.9 KB 未満（1048000 B 程度）は KB のまま小数第 1 位で表す
    def test_rounding_stays_in_kilobytes_below_carry(self):
        self.assertEqual(format_file_size_ja(1048000), "1023.4 KB")

    # 最大単位は GB のまま。1024 GB も GB の整数で表す
    def test_largest_unit_is_gigabyte(self):
        self.assertEqual(format_file_size_ja(1024 ** 4), "1024 GB")

    # 負数は ValueError にする
    def test_negative_raises_value_error(self):
        with self.assertRaises(ValueError):
            format_file_size_ja(-1)

    # 文字列・浮動小数点・None・bool は TypeError にする
    def test_wrong_type_raises_type_error(self):
        for bad in ("1024", 1.5, None, True):
            with self.subTest(value=bad):
                with self.assertRaises(TypeError):
                    format_file_size_ja(bad)


if __name__ == "__main__":
    unittest.main()
