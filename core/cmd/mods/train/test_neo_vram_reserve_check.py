import unittest

from neo_vram_reserve_check import neo_vram_reserve_check


class NeoVramReserveCheckTest(unittest.TestCase):
    # 正常系: 予約が空き以下なら ok になることを確認する

    def test_reserve_within_free_is_ok(self):
        self.assertEqual(neo_vram_reserve_check(4.0, 8.0), {"ok": True, "problems": []})

    def test_reserve_equal_to_free_is_ok(self):
        self.assertEqual(neo_vram_reserve_check(8.0, 8.0), {"ok": True, "problems": []})

    def test_zero_values_are_accepted(self):
        self.assertEqual(neo_vram_reserve_check(0.0, 0.0), {"ok": True, "problems": []})

    # 予約が空きを超える場合は problems に入ることを確認する

    def test_reserve_over_free_is_reported(self):
        self.assertEqual(
            neo_vram_reserve_check(9.5, 8.0),
            {"ok": False, "problems": ["予約が空きを超える"]},
        )

    # 拒否系: 範囲外と型違いを確認する

    def test_negative_or_nonfinite_is_value_error(self):
        with self.assertRaises(ValueError):
            neo_vram_reserve_check(-1.0, 8.0)
        with self.assertRaises(ValueError):
            neo_vram_reserve_check(1.0, -8.0)
        with self.assertRaises(ValueError):
            neo_vram_reserve_check(float("nan"), 8.0)
        with self.assertRaises(ValueError):
            neo_vram_reserve_check(1.0, float("inf"))

    def test_bool_and_wrong_types_are_type_error(self):
        with self.assertRaises(TypeError):
            neo_vram_reserve_check(True, 8.0)
        with self.assertRaises(TypeError):
            neo_vram_reserve_check(1.0, False)
        with self.assertRaises(TypeError):
            neo_vram_reserve_check("1.0", 8.0)


if __name__ == "__main__":
    unittest.main()
