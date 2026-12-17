# neo_resource_tier の試験。正常・不正・空の入力を確かめる。標準ライブラリ unittest のみ。
# 判断: 試験は同じフォルダの neo_resource_tier を import する（python3 -m unittest をこのフォルダで実行する前提）

import unittest

from neo_resource_tier import classify_tier


# {"責務":{"TestClassifyTier":"classify_tier の正常・不正・境界の入力を確かめる"},
#  "処理":["GPU が無い時の cpu_only を確かめる","VRAM の境界ごとの区分を確かめる","RAM 8 未満の段階的な引き下げを確かめる","負の値・NaN・無限大・型違いで例外が出ることを確かめる"],
#  "フィールド":{},
#  "補足":["unittest.TestCase を継承する"]}
class TestClassifyTier(unittest.TestCase):

    # GPU が無ければ、VRAM と RAM に関係なく cpu_only
    def test_no_gpu_is_cpu_only(self):
        self.assertEqual(classify_tier(24, 64, False), "cpu_only")
        self.assertEqual(classify_tier(0, 0, False), "cpu_only")

    # VRAM の境界（16 以上 gpu_high、8 以上 gpu_mid、正の値 gpu_low）
    def test_vram_boundaries(self):
        self.assertEqual(classify_tier(16, 32, True), "gpu_high")
        self.assertEqual(classify_tier(15.9, 32, True), "gpu_mid")
        self.assertEqual(classify_tier(8, 32, True), "gpu_mid")
        self.assertEqual(classify_tier(7.9, 32, True), "gpu_low")
        self.assertEqual(classify_tier(0.5, 32, True), "gpu_low")

    # VRAM が 0 の時は使える VRAM が無いとみなし cpu_only
    def test_zero_vram_is_cpu_only(self):
        self.assertEqual(classify_tier(0, 32, True), "cpu_only")
        self.assertEqual(classify_tier(0.0, 32, True), "cpu_only")

    # RAM が 8 未満なら 1 段下げる
    def test_low_ram_downgrades_one_step(self):
        self.assertEqual(classify_tier(16, 7.9, True), "gpu_mid")
        self.assertEqual(classify_tier(8, 4, True), "gpu_low")
        self.assertEqual(classify_tier(4, 4, True), "cpu_only")

    # RAM がちょうど 8 なら下げない
    def test_ram_exactly_eight_does_not_downgrade(self):
        self.assertEqual(classify_tier(16, 8, True), "gpu_high")
        self.assertEqual(classify_tier(8, 8, True), "gpu_mid")

    # cpu_only は RAM が少なくてもそれ以上下げない
    def test_cpu_only_stays_cpu_only_with_low_ram(self):
        self.assertEqual(classify_tier(0, 1, True), "cpu_only")

    # 負の量は ValueError
    def test_negative_values_raise_value_error(self):
        with self.assertRaises(ValueError):
            classify_tier(-1, 16, True)
        with self.assertRaises(ValueError):
            classify_tier(8, -0.1, True)

    # NaN と無限大は ValueError
    def test_nan_and_inf_raise_value_error(self):
        with self.assertRaises(ValueError):
            classify_tier(float("nan"), 16, True)
        with self.assertRaises(ValueError):
            classify_tier(8, float("inf"), True)

    # 数値でない、bool、has_gpu が bool でない場合は TypeError
    def test_wrong_types_raise_type_error(self):
        with self.assertRaises(TypeError):
            classify_tier("8", 16, True)
        with self.assertRaises(TypeError):
            classify_tier(8, None, True)
        with self.assertRaises(TypeError):
            classify_tier(True, 16, True)
        with self.assertRaises(TypeError):
            classify_tier(8, 16, 1)
        with self.assertRaises(TypeError):
            classify_tier(8, 16, "yes")


if __name__ == "__main__":
    unittest.main()
