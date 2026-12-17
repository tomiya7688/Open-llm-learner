# neo_gpu_text の試験。正常な 1 行と、範囲外・型違いの拒否を確かめる。標準ライブラリ unittest のみ。ネットワークは使わない。

import unittest

from neo_gpu_text import gpu_line


# {"責務":{"GpuLineTest":"gpu_line の 1 行の表記、範囲の境目、範囲外・型の違う入力を確かめる"},
#  "処理":["仕様の例と境目（0 と 100、0 MB）の表記を確かめる","範囲外の使用率と負の VRAM が ValueError になることを確かめる","bool・float・str が TypeError になることを確かめる"]}
class GpuLineTest(unittest.TestCase):
    # 正常: 仕様の例の表記
    def test_example_line(self):
        self.assertEqual(gpu_line(40, 2048), "GPU 40% ・ VRAM 2048MB")

    # 正常: 境目の値（使用率 0 と 100、VRAM 0）も受け付ける
    def test_boundary_values(self):
        self.assertEqual(gpu_line(0, 0), "GPU 0% ・ VRAM 0MB")
        self.assertEqual(gpu_line(100, 0), "GPU 100% ・ VRAM 0MB")

    # 拒否: 使用率が 0〜100 の外、VRAM が負の時は ValueError
    def test_out_of_range_is_rejected(self):
        with self.assertRaises(ValueError):
            gpu_line(101, 1024)
        with self.assertRaises(ValueError):
            gpu_line(-1, 1024)
        with self.assertRaises(ValueError):
            gpu_line(50, -1)

    # 拒否: bool・float・str は TypeError
    def test_wrong_type_is_rejected(self):
        with self.assertRaises(TypeError):
            gpu_line(True, 1024)
        with self.assertRaises(TypeError):
            gpu_line(40.0, 1024)
        with self.assertRaises(TypeError):
            gpu_line(40, "2048")


if __name__ == "__main__":
    unittest.main()
