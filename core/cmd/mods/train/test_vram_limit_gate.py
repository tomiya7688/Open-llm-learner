"""vram_limit_gate の単体試験（Z224）。GPU は使わず、見積もりの関数は固定の値で確かめる。"""

import unittest

import vram_limit_gate
from vram_limit_gate import check_vram_limit, estimate_vram_gb


class CheckVramLimitTest(unittest.TestCase):
    # vram_gb が無い要求は上限なしとして None を返す。
    def test_no_key_means_no_limit(self):
        self.assertIsNone(check_vram_limit({"dataset": "x"}, 5.0))

    # vram_gb が None の要求も上限なしとして None を返す。
    def test_none_means_no_limit(self):
        self.assertIsNone(check_vram_limit({"vram_gb": None}, 5.0))

    # vram_gb が 0 の時は数として不正なので ValueError を出す。
    def test_zero_is_rejected(self):
        with self.assertRaises(ValueError) as cm:
            check_vram_limit({"vram_gb": 0}, 1.0)
        self.assertIn("0 より大きい数", str(cm.exception))

    # 見積もりが上限以下なら、例外を出さず None を返す（学習を続ける）。
    def test_estimate_under_limit_passes(self):
        self.assertIsNone(check_vram_limit({"vram_gb": 8}, 3.5))

    # 見積もりが上限を超えたら、両方の数を含む ValueError を出す。
    def test_estimate_over_limit_raises_with_both_numbers(self):
        with self.assertRaises(ValueError) as cm:
            check_vram_limit({"vram_gb": 2.0}, 3.25)
        msg = str(cm.exception)
        self.assertIn("3.25", msg)
        self.assertIn("2.00", msg)
        self.assertIn("学習を始めません", msg)

    # 負の数・bool・文字列・無限大は数として不正なので ValueError を出す。
    def test_invalid_values_are_rejected(self):
        for bad in (-1, True, "4", float("inf"), float("nan")):
            with self.subTest(value=bad):
                with self.assertRaises(ValueError):
                    check_vram_limit({"vram_gb": bad}, 1.0)

    # 見積もりが無い（None）時は、正しい上限でも None を返す。
    def test_no_estimate_returns_none(self):
        self.assertIsNone(check_vram_limit({"vram_gb": 4}, None))


class EstimateVramGbTest(unittest.TestCase):
    # 見積もりは既存の hardware.estimate_train_bytes をバイトから GB にしたものになる。
    def test_estimate_is_bytes_divided_by_1e9(self):
        cfg = {"d_model": 64, "n_layer": 2, "arch": "transformer", "batch_size": 16, "context": 64}
        import hardware
        expected = hardware.estimate_train_bytes(cfg) / vram_limit_gate.BYTES_PER_GB
        self.assertAlmostEqual(estimate_vram_gb(cfg), expected)
        self.assertIsInstance(estimate_vram_gb(cfg), float)


if __name__ == "__main__":
    unittest.main()
