"""hw_profile の単体試験（Issue #158）。"""

import unittest

from hw_profile import capacity_check, describe, parse_profile, storage_mode, tier


# {"責務":"試験用のプロファイル生成","処理":["既定値 0 の辞書に指定値を上書きする","parse_profile を通して正規化済みの辞書を返す"],"引数":{"overrides":"上書きするキーと値"},"戻り値":"正規化済みのプロファイル辞書","エラー":"overrides が不正なら ValueError"}
def make_profile(**overrides):
    base = {"ram_gb": 0, "vram_gb": 0, "ssd_gb": 0, "cpu_cores": 0}
    base.update(overrides)
    return parse_profile(base)


class ParseProfileTest(unittest.TestCase):
    # 正常系：全キーを指定した場合に型付きの辞書が返ること
    def test_happy_path_returns_typed_dict(self):
        result = parse_profile({"ram_gb": 16, "vram_gb": 8.5, "ssd_gb": 512, "cpu_cores": 8})
        self.assertEqual(
            result,
            {"ram_gb": 16.0, "vram_gb": 8.5, "ssd_gb": 512.0, "cpu_cores": 8},
        )
        self.assertIsInstance(result["ram_gb"], float)
        self.assertIsInstance(result["cpu_cores"], int)

    # 正常系：欠けたキーが 0 として補われること
    def test_missing_keys_default_to_zero(self):
        result = parse_profile({})
        self.assertEqual(result, {"ram_gb": 0.0, "vram_gb": 0.0, "ssd_gb": 0.0, "cpu_cores": 0})

    # 異常系：dict 以外は TypeError になること
    def test_non_dict_raises_type_error(self):
        with self.assertRaises(TypeError):
            parse_profile([("ram_gb", 16)])
        with self.assertRaises(TypeError):
            parse_profile(None)

    # 異常系：bool は数値として拒否されること
    def test_bool_raises_value_error(self):
        with self.assertRaises(ValueError) as ctx:
            parse_profile({"ram_gb": True})
        self.assertIn("ram_gb", str(ctx.exception))

    # 異常系：負数は拒否されること
    def test_negative_raises_value_error(self):
        with self.assertRaises(ValueError):
            parse_profile({"vram_gb": -1})

    # 異常系：NaN と無限大は拒否されること
    def test_nan_and_inf_raise_value_error(self):
        with self.assertRaises(ValueError):
            parse_profile({"ssd_gb": float("nan")})
        with self.assertRaises(ValueError):
            parse_profile({"ssd_gb": float("inf")})

    # 異常系：文字列など非数は拒否されること
    def test_non_number_raises_value_error(self):
        with self.assertRaises(ValueError):
            parse_profile({"cpu_cores": "8"})

    # 境界値：0 は有効な値として受け入れられること
    def test_zero_is_accepted(self):
        result = parse_profile({"ram_gb": 0})
        self.assertEqual(result["ram_gb"], 0.0)


class TierTest(unittest.TestCase):
    # 正常系：RAM が大きい場合に RAM 側の値で区分されること
    def test_ram_drives_tier_when_larger(self):
        self.assertEqual(tier(make_profile(ram_gb=40, vram_gb=0)), "large")

    # 正常系：VRAM が大きい場合に VRAM 側の値で区分されること
    def test_vram_drives_tier_when_larger(self):
        self.assertEqual(tier(make_profile(ram_gb=4, vram_gb=12)), "medium")

    # 境界値：8 GB ちょうどは medium になること
    def test_boundary_8_is_medium(self):
        self.assertEqual(tier(make_profile(ram_gb=8)), "medium")

    # 境界値：32 GB ちょうどは large になること
    def test_boundary_32_is_large(self):
        self.assertEqual(tier(make_profile(vram_gb=32)), "large")

    # 境界値：8 未満は small になること
    def test_below_8_is_small(self):
        self.assertEqual(tier(make_profile(ram_gb=7.9, vram_gb=7.9)), "small")


class StorageModeTest(unittest.TestCase):
    # 境界値：RAM 16 GB ちょうどは in_memory になること
    def test_boundary_ram_16_is_in_memory(self):
        self.assertEqual(storage_mode(make_profile(ram_gb=16)), "in_memory")

    # 正常系：RAM が不足し SSD が十分なら ssd_streaming になること
    def test_ssd_streaming_when_ram_short_and_ssd_enough(self):
        self.assertEqual(storage_mode(make_profile(ram_gb=8, ssd_gb=64)), "ssd_streaming")

    # 境界値：SSD 64 GB ちょうどは ssd_streaming の条件を満たすこと
    def test_boundary_ssd_64_is_streaming(self):
        self.assertEqual(storage_mode(make_profile(ram_gb=15.9, ssd_gb=64)), "ssd_streaming")

    # 境界値：SSD が 64 GB 未満なら cpu_slow_only になること
    def test_cpu_slow_only_when_ssd_below_64(self):
        self.assertEqual(storage_mode(make_profile(ram_gb=4, ssd_gb=63.9)), "cpu_slow_only")


class DescribeTest(unittest.TestCase):
    # 正常系：区分と保持方式を含む一行説明になること
    def test_describe_contains_tier_and_storage_mode(self):
        text = describe(make_profile(ram_gb=32, vram_gb=24, ssd_gb=1000, cpu_cores=16))
        self.assertIn("区分: large", text)
        self.assertIn("保持方式: in_memory", text)
        self.assertNotIn("\n", text)


class CapacityCheckTest(unittest.TestCase):
    # 正常系：要求を満たす場合に空リストが返ること
    def test_enough_returns_empty_list(self):
        profile = make_profile(ram_gb=32, vram_gb=12)
        self.assertEqual(capacity_check(profile, 16, 8), [])

    # 境界値：要求ちょうどの場合は不足と判定しないこと
    def test_exact_match_returns_empty_list(self):
        profile = make_profile(ram_gb=16, vram_gb=8)
        self.assertEqual(capacity_check(profile, 16, 8), [])

    # 正常系：RAM のみ不足した場合に RAM のメッセージだけが返ること
    def test_ram_shortfall_message(self):
        profile = make_profile(ram_gb=8, vram_gb=24)
        messages = capacity_check(profile, 16, 8)
        self.assertEqual(len(messages), 1)
        self.assertIn("RAM が不足しています", messages[0])
        self.assertIn("必要 16 GB", messages[0])
        self.assertIn("現在 8 GB", messages[0])

    # 正常系：VRAM のみ不足した場合に VRAM のメッセージだけが返ること
    def test_vram_shortfall_message(self):
        profile = make_profile(ram_gb=64, vram_gb=4)
        messages = capacity_check(profile, 16, 8)
        self.assertEqual(len(messages), 1)
        self.assertIn("VRAM が不足しています", messages[0])

    # 正常系：両方不足した場合に二件のメッセージが返ること
    def test_both_shortfalls_return_two_messages(self):
        profile = make_profile(ram_gb=2, vram_gb=2)
        messages = capacity_check(profile, 16, 8)
        self.assertEqual(len(messages), 2)

    # 異常系：需要値が不正なら ValueError になること
    def test_invalid_need_raises_value_error(self):
        profile = make_profile(ram_gb=8)
        with self.assertRaises(ValueError):
            capacity_check(profile, -1, 0)
        with self.assertRaises(ValueError):
            capacity_check(profile, 16, True)


if __name__ == "__main__":
    unittest.main()
