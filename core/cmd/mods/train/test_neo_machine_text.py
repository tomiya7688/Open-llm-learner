# neo_machine_text の試験。正常な値・GPU なしの表記・拒否される値を確かめる。標準ライブラリ unittest のみ。ネットワークは使わない。

import unittest

from neo_machine_text import machine_line


# {"責務":{"MachineLineTest":"machine_line の日本語の行、GPU の有無、不正な型と値の拒否を確かめる"},
#  "処理":["GPU ありの行を確かめる","GPU なしの行を確かめる","負の値・nan・bool・文字列・GPU の型違いを拒否するか確かめる"]}
class MachineLineTest(unittest.TestCase):
    # 正常: GPU ありの行は「VRAM 16.0GB・RAM 32.0GB・GPU あり」
    def test_with_gpu(self):
        self.assertEqual(machine_line(16.0, 32.0, True), "VRAM 16.0GB・RAM 32.0GB・GPU あり")

    # 正常: 整数の値は小数 1 桁で出る
    def test_integer_values_are_formatted(self):
        self.assertEqual(machine_line(8, 16, True), "VRAM 8.0GB・RAM 16.0GB・GPU あり")

    # 正常: GPU なしの時は末尾が「GPU なし」になる
    def test_without_gpu(self):
        self.assertEqual(machine_line(0.0, 64.5, False), "VRAM 0.0GB・RAM 64.5GB・GPU なし")

    # 正常: 小数 2 桁目は 1 桁に丸められる
    def test_decimal_rounded_to_one_place(self):
        self.assertEqual(machine_line(12.25, 31.9, True), "VRAM 12.2GB・RAM 31.9GB・GPU あり")

    # 拒否: 負の値は ValueError
    def test_negative_value_rejected(self):
        with self.assertRaises(ValueError):
            machine_line(-1.0, 32.0, True)

    # 拒否: nan と inf は ValueError
    def test_non_finite_values_rejected(self):
        with self.assertRaises(ValueError):
            machine_line(float("nan"), 32.0, True)
        with self.assertRaises(ValueError):
            machine_line(16.0, float("inf"), False)

    # 拒否: bool・文字列の数値は TypeError、has_gpu が bool でなければ TypeError
    def test_wrong_types_rejected(self):
        with self.assertRaises(TypeError):
            machine_line(True, 32.0, True)
        with self.assertRaises(TypeError):
            machine_line(16.0, "32", True)
        with self.assertRaises(TypeError):
            machine_line(16.0, 32.0, 1)


if __name__ == "__main__":
    unittest.main()
