# neo_tier_probe の試験。正常・不正・空の入力を確かめる。標準ライブラリ unittest のみ。ネットワークは使わない。

import unittest

from neo_tier_probe import probe


# {"責務":{"TierProbeTest":"probe の正常な階層と既定値、必須鍵の欠落、型違い・範囲外の入力を確かめる"},
#  "処理":["正常な機械で階層と config が出ることを確かめる","必須鍵が欠けた時と空の辞書で ValueError になることを確かめる","型違い・範囲外の値が例外になることを確かめる"]}
class TierProbeTest(unittest.TestCase):
    # 正常: VRAM 12・RAM 16・GPU 有りなら gpu_mid と、その既定値になる
    def test_gpu_mid_config(self):
        result = probe({"vram_gb": 12.0, "ram_gb": 16.0, "has_gpu": True})
        self.assertEqual(result["tier"], "gpu_mid")
        self.assertEqual(result["config"], {"tier": "gpu_mid", "layers": "MMMW MMMG", "mode": "idle"})

    # 正常: VRAM 24・RAM 32・GPU 有りなら gpu_high と full モード
    def test_gpu_high_uses_full_mode(self):
        result = probe({"vram_gb": 24.0, "ram_gb": 32.0, "has_gpu": True})
        self.assertEqual(result["tier"], "gpu_high")
        self.assertEqual(result["config"]["mode"], "full")
        self.assertEqual(result["config"]["layers"], "MMMW MMMG MMMW MMMG")

    # 正常: GPU が無ければ cpu_only になる
    def test_no_gpu_is_cpu_only(self):
        result = probe({"vram_gb": 0.0, "ram_gb": 32.0, "has_gpu": False})
        self.assertEqual(result["tier"], "cpu_only")
        self.assertEqual(result["config"], {"tier": "cpu_only", "layers": "MMMG", "mode": "idle"})

    # 正常: 必須鍵以外の鍵は無視する
    def test_extra_keys_are_ignored(self):
        result = probe({"vram_gb": 6.0, "ram_gb": 16.0, "has_gpu": True, "name": "x"})
        self.assertEqual(result["tier"], "gpu_low")

    # 不正: 必須鍵が 1 つでも欠けたら ValueError
    def test_missing_key_raises_value_error(self):
        with self.assertRaises(ValueError):
            probe({"vram_gb": 12.0, "ram_gb": 16.0})

    # 空: 空の辞書は必須鍵が無いので ValueError
    def test_empty_dict_raises_value_error(self):
        with self.assertRaises(ValueError):
            probe({})

    # 不正: machine が辞書でなければ TypeError
    def test_non_dict_raises_type_error(self):
        with self.assertRaises(TypeError):
            probe(["vram_gb", "ram_gb", "has_gpu"])

    # 不正: vram_gb が文字列なら TypeError（classify_tier が検査する）
    def test_string_vram_raises_type_error(self):
        with self.assertRaises(TypeError):
            probe({"vram_gb": "12", "ram_gb": 16.0, "has_gpu": True})

    # 不正: has_gpu が bool でなければ TypeError
    def test_non_bool_has_gpu_raises_type_error(self):
        with self.assertRaises(TypeError):
            probe({"vram_gb": 12.0, "ram_gb": 16.0, "has_gpu": "yes"})

    # 不正: 負の VRAM は ValueError
    def test_negative_vram_raises_value_error(self):
        with self.assertRaises(ValueError):
            probe({"vram_gb": -1.0, "ram_gb": 16.0, "has_gpu": True})


if __name__ == "__main__":
    unittest.main()
