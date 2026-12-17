# neo_tier_help の試験。正常な符号と拒否される入力を確かめる。標準ライブラリ unittest のみ。ネットワークは使わない。

import unittest

from neo_tier_help import tier_default_layers


# {"責務":{"TierDefaultLayersTest":"tier_default_layers の既定の層構成、未知の符号、型の違う入力を確かめる"},
#  "処理":["4 種の符号の層構成を確かめる","未知の符号（空文字を含む）が ValueError になることを確かめる","型の違う入力が TypeError になることを確かめる"]}
class TierDefaultLayersTest(unittest.TestCase):
    # 正常: cpu_only は MMMG
    def test_cpu_only_layers(self):
        self.assertEqual(tier_default_layers("cpu_only"), "MMMG")

    # 正常: gpu_high は MMMW MMMG を 2 回並べた層構成
    def test_gpu_high_layers(self):
        self.assertEqual(tier_default_layers("gpu_high"), "MMMW MMMG MMMW MMMG")

    # 正常: gpu_low と gpu_mid は同じ層構成
    def test_gpu_low_and_mid_are_same(self):
        self.assertEqual(tier_default_layers("gpu_low"), "MMMW MMMG")
        self.assertEqual(tier_default_layers("gpu_mid"), "MMMW MMMG")

    # 拒否: 未知の符号、大文字、空文字は ValueError
    def test_unknown_tier_is_rejected(self):
        for tier in ("gpu_ultra", "GPU_LOW", " cpu_only", ""):
            with self.subTest(tier=tier):
                with self.assertRaises(ValueError):
                    tier_default_layers(tier)

    # 拒否: str 以外（None・数値・bool）は TypeError
    def test_non_str_is_rejected(self):
        for tier in (None, 1, True):
            with self.subTest(tier=tier):
                with self.assertRaises(TypeError):
                    tier_default_layers(tier)


if __name__ == "__main__":
    unittest.main()
