"""hardware_tier.classify_hardware の単体試験。"""

import unittest

from hardware_tier import classify_hardware


class ClassifyHardwareTest(unittest.TestCase):
    # 区分: GPU も RAM も 4 GB 未満なら storage_only（GPU 有無より優先）。
    def test_storage_only_when_gpu_and_ram_both_below_4gb(self):
        self.assertEqual(classify_hardware(3.9, 3.9, True), "storage_only")
        self.assertEqual(classify_hardware(0, 0, False), "storage_only")

    # 区分: RAM が 4 GB 以上なら storage_only ではない。
    def test_ram_at_4gb_is_not_storage_only(self):
        self.assertEqual(classify_hardware(0, 4, False), "cpu_only")

    # 区分: VRAM が 4 GB 以上なら storage_only ではない。
    def test_vram_at_4gb_is_not_storage_only(self):
        self.assertEqual(classify_hardware(4, 3, True), "low_ram")

    # 区分: GPU が無ければ cpu_only（RAM が十分でも）。
    def test_cpu_only_when_no_gpu(self):
        self.assertEqual(classify_hardware(0, 32, False), "cpu_only")
        self.assertEqual(classify_hardware(30, 32, False), "cpu_only")

    # 区分: GPU があり RAM が 8 GB 未満なら low_ram。
    def test_low_ram_when_ram_below_8gb_with_gpu(self):
        self.assertEqual(classify_hardware(12, 7.9, True), "low_ram")

    # 区分: RAM がちょうど 8 GB なら low_ram ではない。
    def test_ram_at_8gb_is_not_low_ram(self):
        self.assertEqual(classify_hardware(12, 8, True), "gaming")

    # 区分: VRAM が 24 GB 超なら workstation。
    def test_workstation_when_vram_above_24gb(self):
        self.assertEqual(classify_hardware(24.1, 32, True), "workstation")

    # 区分: VRAM がちょうど 24 GB なら workstation ではない。
    def test_vram_at_24gb_is_not_workstation(self):
        self.assertEqual(classify_hardware(24, 32, True), "gaming")

    # 区分: 上記以外は gaming。
    def test_gaming_for_typical_gpu_machine(self):
        self.assertEqual(classify_hardware(8, 16, True), "gaming")
        self.assertEqual(classify_hardware(16, 64, True), "gaming")

    # 優先順位: storage_only は cpu_only より先に判定される（GPU 無し・小容量）。
    def test_storage_only_takes_priority_over_cpu_only(self):
        self.assertEqual(classify_hardware(0, 2, False), "storage_only")

    # 優先順位: cpu_only は low_ram より先に判定される（GPU 無し・RAM 少なめ）。
    def test_cpu_only_takes_priority_over_low_ram(self):
        self.assertEqual(classify_hardware(0, 6, False), "cpu_only")

    # 優先順位: low_ram は workstation より先に判定される（VRAM 大・RAM 少）。
    def test_low_ram_takes_priority_over_workstation(self):
        self.assertEqual(classify_hardware(48, 6, True), "low_ram")

    # 優先順位: GPU があり VRAM 4 GB 未満で RAM が十分なら gaming（残りの区分）。
    def test_small_vram_with_enough_ram_falls_to_gaming(self):
        self.assertEqual(classify_hardware(2, 16, True), "gaming")

    # 型: 整数の入力も受け付ける。
    def test_accepts_int_amounts(self):
        self.assertEqual(classify_hardware(8, 16, True), "gaming")

    # 型: 数値でない引数は TypeError（bool を含む）。
    def test_non_number_raises_type_error(self):
        with self.assertRaises(TypeError):
            classify_hardware("8", 16, True)
        with self.assertRaises(TypeError):
            classify_hardware(8, None, True)
        with self.assertRaises(TypeError):
            classify_hardware(True, 16, True)
        with self.assertRaises(TypeError):
            classify_hardware(8, False, True)

    # 値: 負の値は ValueError。
    def test_negative_raises_value_error(self):
        with self.assertRaises(ValueError):
            classify_hardware(-1, 16, True)
        with self.assertRaises(ValueError):
            classify_hardware(8, -0.5, True)

    # 値: NaN は ValueError。
    def test_nan_raises_value_error(self):
        with self.assertRaises(ValueError):
            classify_hardware(float("nan"), 16, True)

    # 副作用: 不正な入力で例外になっても、判定は行われない（型エラーが先に出る）。
    def test_type_check_runs_before_value_check(self):
        with self.assertRaises(TypeError):
            classify_hardware("x", -1, True)


if __name__ == "__main__":
    unittest.main()
