"""wire_hardware_tier の配信 op の試験です。"""

import unittest

from wire_hardware_tier import OP_NAME, run


class WireHardwareTierTest(unittest.TestCase):
    # 試験の共通の前提を確かめる

    def test_op_name(self):
        # 配信 op の名前が仕様どおりか確かめる
        self.assertEqual(OP_NAME, "utility_hardware_tier_op")

    def test_normal_gaming_tier(self):
        # VRAM 12 GB・RAM 16 GB・GPU あり の場合に gaming になるか確かめる
        self.assertEqual(
            run({"vram_gb": 12, "ram_gb": 16, "has_gpu": True}),
            {"tier": "gaming"},
        )

    def test_no_gpu_gives_cpu_only(self):
        # GPU が無い場合に cpu_only になるか確かめる
        self.assertEqual(
            run({"vram_gb": 0, "ram_gb": 32, "has_gpu": False}),
            {"tier": "cpu_only"},
        )

    def test_workstation_tier(self):
        # VRAM が 24 GB を超える場合に workstation になるか確かめる
        self.assertEqual(
            run({"vram_gb": 48, "ram_gb": 64, "has_gpu": True}),
            {"tier": "workstation"},
        )

    def test_missing_key_raises_value_error(self):
        # 必須キーが欠けていれば ValueError になり、欠けた名前が含まれるか確かめる
        with self.assertRaises(ValueError) as ctx:
            run({"vram_gb": 12, "ram_gb": 16})
        self.assertIn("has_gpu", str(ctx.exception))

    def test_non_dict_raises_type_error(self):
        # dict でない入力は TypeError になるか確かめる
        for bad in (None, [], "vram_gb", 12):
            with self.subTest(params=bad):
                with self.assertRaises(TypeError):
                    run(bad)


if __name__ == "__main__":
    unittest.main()
