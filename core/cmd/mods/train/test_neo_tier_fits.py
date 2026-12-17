# neo_tier_fits の試験。目安を満たす・満たさない判定と不正な階層・VRAM・型の拒否を確かめる。標準ライブラリ unittest のみ。ネットワークは使わない。

import unittest

from neo_tier_fits import tier_fits


# {"責務":{"TierFitsTest":"tier_fits の目安判定、境界、不正な階層と VRAM の拒否を確かめる"}}
class TierFitsTest(unittest.TestCase):
    # 正常: 目安を満たす時は ok True で問題が空
    def test_enough_vram_is_ok(self):
        self.assertEqual(tier_fits("gpu_mid", 16), {"ok": True, "problems": []})

    # 正常: 目安ちょうどと cpu_only（目安 0）は満たす
    def test_exact_boundary_and_cpu_only_are_ok(self):
        self.assertTrue(tier_fits("gpu_low", 6)["ok"])
        self.assertTrue(tier_fits("cpu_only", 0)["ok"])

    # 拒否（問題）: 目安未満は ok False で問題文が 1 件入る
    def test_short_vram_is_not_ok(self):
        result = tier_fits("gpu_high", 12.5)
        self.assertFalse(result["ok"])
        self.assertEqual(len(result["problems"]), 1)

    # 拒否: 未知の階層は ValueError
    def test_unknown_tier_rejected(self):
        with self.assertRaises(ValueError):
            tier_fits("gpu_ultra", 48)

    # 拒否: NaN・負の値は ValueError、bool は TypeError
    def test_invalid_vram_rejected(self):
        with self.assertRaises(ValueError):
            tier_fits("gpu_low", float("nan"))
        with self.assertRaises(ValueError):
            tier_fits("gpu_low", -1)
        with self.assertRaises(TypeError):
            tier_fits("gpu_low", True)


if __name__ == "__main__":
    unittest.main()
