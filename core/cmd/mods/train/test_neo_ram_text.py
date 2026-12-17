# neo_ram_text の試験。標準ライブラリの unittest だけを使う。
# {"責務":{"module":"RAM 容量の一行表示、小数第 1 位の丸め、不正な値の拒否を試験する"}}
import unittest

from neo_ram_text import ram_line


class RamLineTest(unittest.TestCase):
    # {"責務":{"RamLineTest":"ram_line の表示形式と、拒否する入力を試験する"}}

    # 試験名: 整数と小数が「RAM 数値GB」の小数第 1 位で表示される
    def test_formats_with_one_decimal(self):
        # 整数の 32 は 32.0 になり、小数は第 1 位に丸められる
        self.assertEqual(ram_line(32), "RAM 32.0GB")
        self.assertEqual(ram_line(15.96), "RAM 16.0GB")

    # 試験名: 0 は正常値として表示される
    def test_zero_is_allowed(self):
        # 0 は負ではないので、「RAM 0.0GB」になる
        self.assertEqual(ram_line(0.0), "RAM 0.0GB")

    # 試験名: 負・NaN・無限大は ValueError にする
    def test_rejects_negative_and_non_finite(self):
        # 負の値、NaN、無限大はどれも容量として不正
        for bad in (-1.0, float("nan"), float("inf")):
            with self.assertRaises(ValueError):
                ram_line(bad)

    # 試験名: 数値でない値と bool は TypeError にする
    def test_rejects_wrong_type(self):
        # 文字列と bool は数値として扱わない
        with self.assertRaises(TypeError):
            ram_line("32")
        with self.assertRaises(TypeError):
            ram_line(True)


if __name__ == "__main__":
    unittest.main()
