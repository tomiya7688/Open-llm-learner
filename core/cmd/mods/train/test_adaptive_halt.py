"""adaptive_halt.should_halt の単体試験。"""

import unittest

from adaptive_halt import should_halt


class ShouldHaltTest(unittest.TestCase):
    # 停止: 反復数が min_steps 以上で、末尾の変化量が閾値未満。
    def test_halts_when_last_delta_below_threshold_after_min_steps(self):
        result = should_halt([1.0, 0.5, 0.01], threshold=0.1, min_steps=3)
        self.assertEqual(result, {"halt": True, "steps": 3, "last_delta": 0.01})

    # 継続: 末尾の変化量が閾値以上なら停止しない。
    def test_continues_when_last_delta_at_or_above_threshold(self):
        result = should_halt([0.5, 0.01, 0.1], threshold=0.1, min_steps=2)
        self.assertFalse(result["halt"])
        self.assertEqual(result["steps"], 3)
        self.assertEqual(result["last_delta"], 0.1)

    # 継続: 変化量が十分小さくても、反復数が min_steps 未満なら停止しない。
    def test_continues_when_steps_below_min_steps(self):
        result = should_halt([0.001, 0.001], threshold=0.1, min_steps=3)
        self.assertEqual(result, {"halt": False, "steps": 2, "last_delta": 0.001})

    # 継続: deltas が空なら停止せず、last_delta は None。
    def test_empty_deltas_does_not_halt(self):
        result = should_halt([], threshold=0.1, min_steps=1)
        self.assertEqual(result, {"halt": False, "steps": 0, "last_delta": None})

    # 境界: 末尾の変化量がちょうど min_steps 回目で閾値未満なら停止する。
    def test_halts_exactly_at_min_steps_boundary(self):
        result = should_halt([0.0], threshold=0.1, min_steps=1)
        self.assertTrue(result["halt"])
        self.assertEqual(result["steps"], 1)

    # エラー: threshold が 0 以下、または有限でない場合は ValueError。
    def test_invalid_threshold_raises(self):
        for bad in (0.0, -0.1, float("nan"), float("inf")):
            with self.subTest(threshold=bad):
                with self.assertRaises(ValueError):
                    should_halt([0.1], threshold=bad, min_steps=1)

    # エラー: min_steps が int でない、または 1 未満の場合は ValueError。
    def test_invalid_min_steps_raises(self):
        for bad in (0, -1, 1.5, "3", True):
            with self.subTest(min_steps=bad):
                with self.assertRaises(ValueError):
                    should_halt([0.1], threshold=0.1, min_steps=bad)

    # エラー: deltas に負数・NaN・無限大が含まれる場合は ValueError。
    def test_invalid_deltas_raises(self):
        for bad in ([0.1, -0.01], [0.1, float("nan")], [float("inf")]):
            with self.subTest(deltas=bad):
                with self.assertRaises(ValueError):
                    should_halt(bad, threshold=0.1, min_steps=1)


if __name__ == "__main__":
    unittest.main()
