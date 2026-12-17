import unittest

from neo_mem_pressure_level import mem_pressure_level


class MemPressureLevelTest(unittest.TestCase):
    # 正常系: 低・中・高の代表値を確認する

    def test_typical_levels(self):
        self.assertEqual(mem_pressure_level(0.0), "低")
        self.assertEqual(mem_pressure_level(0.5), "低")
        self.assertEqual(mem_pressure_level(0.7), "中")
        self.assertEqual(mem_pressure_level(0.9), "高")

    def test_int_zero_and_one(self):
        self.assertEqual(mem_pressure_level(0), "低")
        self.assertEqual(mem_pressure_level(1), "高")

    # 境界値: 0.6 と 0.85 の前後を確認する

    def test_boundary_0_6(self):
        self.assertEqual(mem_pressure_level(0.599), "低")
        self.assertEqual(mem_pressure_level(0.6), "中")

    def test_boundary_0_85(self):
        self.assertEqual(mem_pressure_level(0.849), "中")
        self.assertEqual(mem_pressure_level(0.85), "高")

    # 値エラー系: 範囲外と非有限は ValueError にする

    def test_out_of_range_raises_value_error(self):
        for ratio in (-0.1, 1.1, float("nan"), float("inf")):
            with self.assertRaises(ValueError):
                mem_pressure_level(ratio)

    def test_returns_one_of_three_labels(self):
        for ratio in (0.0, 0.7, 1.0):
            self.assertIn(mem_pressure_level(ratio), ("低", "中", "高"))

    def test_just_above_zero_is_low(self):
        self.assertEqual(mem_pressure_level(0.001), "低")

    # 型エラー系: 数値以外（bool を含む）は TypeError にする

    def test_rejects_wrong_types(self):
        for ratio in ("0.5", None, False):
            with self.assertRaises(TypeError):
                mem_pressure_level(ratio)

    def test_true_is_type_error(self):
        with self.assertRaises(TypeError):
            mem_pressure_level(True)


if __name__ == "__main__":
    unittest.main()
