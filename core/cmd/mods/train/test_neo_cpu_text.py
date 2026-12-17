# neo_cpu_text の試験。正常な 1 行と、範囲外・型違いの拒否を確かめる。標準ライブラリ unittest のみ。ネットワークは使わない。

import unittest

from neo_cpu_text import cpu_line


# {"責務":{"CpuLineTest":"cpu_line の 1 行の表記、境目、範囲外・型の違う入力を確かめる"},
#  "処理":["仕様の例と使用数と全数が等しい時の表記を確かめる","0 以下、または全数超過が ValueError になることを確かめる","bool・float・str が TypeError になることを確かめる"]}
class CpuLineTest(unittest.TestCase):
    # 正常: 仕様の例の表記
    def test_example_line(self):
        self.assertEqual(cpu_line(2, 4), "コア 2/4 を使用")

    # 正常: 使用数と全数が等しい時も受け付ける（4/4）
    def test_all_cores_used(self):
        self.assertEqual(cpu_line(4, 4), "コア 4/4 を使用")

    # 拒否: 使用数が全数を超える、または 0 以下は ValueError
    def test_out_of_range_is_rejected(self):
        with self.assertRaises(ValueError):
            cpu_line(5, 4)
        with self.assertRaises(ValueError):
            cpu_line(0, 4)
        with self.assertRaises(ValueError):
            cpu_line(1, 0)

    # 拒否: bool・float・str は TypeError
    def test_wrong_type_is_rejected(self):
        with self.assertRaises(TypeError):
            cpu_line(True, 4)
        with self.assertRaises(TypeError):
            cpu_line(2.0, 4)
        with self.assertRaises(TypeError):
            cpu_line(2, "4")


if __name__ == "__main__":
    unittest.main()
