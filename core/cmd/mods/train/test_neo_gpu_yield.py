# neo_gpu_yield の試験。標準ライブラリの unittest だけを使う。
# {"責務":{"module":"方針ごとの判定、閾値の境界、理由の文、不正な型と範囲を試験する"}}
import unittest

from neo_gpu_yield import should_yield


class ShouldYieldTest(unittest.TestCase):
    # {"責務":{"ShouldYieldTest":"should_yield の判定と理由、拒否する入力を試験する"}}

    # 試験名: always は使用率に関係なく譲る
    def test_always_yields_regardless_of_usage(self):
        for usage in [0.0, 0.5, 1.0]:
            with self.subTest(usage=usage):
                result = should_yield(usage, "always")
                self.assertTrue(result["yield"])
                self.assertIsInstance(result["reason"], str)

    # 試験名: keep は使用率に関係なく譲らない
    def test_keep_never_yields(self):
        for usage in [0.0, 0.9, 1.0]:
            with self.subTest(usage=usage):
                self.assertFalse(should_yield(usage, "keep")["yield"])

    # 試験名: yield_when_busy は 0.8 ちょうどで譲る
    def test_yield_when_busy_yields_at_threshold(self):
        self.assertTrue(should_yield(0.8, "yield_when_busy")["yield"])
        self.assertTrue(should_yield(1, "yield_when_busy")["yield"])

    # 試験名: yield_when_busy は 0.8 未満では譲らない
    def test_yield_when_busy_keeps_below_threshold(self):
        self.assertFalse(should_yield(0.79, "yield_when_busy")["yield"])
        self.assertFalse(should_yield(0, "yield_when_busy")["yield"])

    # 試験名: 戻り値は yield と reason の 2 つを持ち、reason は空でない文になる
    def test_result_has_yield_and_reason(self):
        result = should_yield(0.5, "keep")
        self.assertEqual(set(result.keys()), {"yield", "reason"})
        self.assertIsInstance(result["yield"], bool)
        self.assertTrue(result["reason"])

    # 試験名: 使用率が範囲外（負・1 超・NaN）は ValueError になる
    def test_usage_out_of_range_raises_value_error(self):
        for bad in [-0.1, 1.01, float("nan")]:
            with self.subTest(usage=bad):
                with self.assertRaises(ValueError):
                    should_yield(bad, "keep")

    # 試験名: 既定の3つ以外の policy（空文字・大文字を含む）は ValueError になる
    def test_unknown_policy_raises_value_error(self):
        for bad in ["", "ALWAYS", " keep", "never"]:
            with self.subTest(policy=bad):
                with self.assertRaises(ValueError):
                    should_yield(0.5, bad)

    # 試験名: 使用率が数でない・bool は TypeError になる
    def test_usage_wrong_type_raises_type_error(self):
        for bad in ["0.5", None, True]:
            with self.subTest(usage=bad):
                with self.assertRaises(TypeError):
                    should_yield(bad, "keep")

    # 試験名: policy が str でない時は TypeError になる
    def test_policy_wrong_type_raises_type_error(self):
        for bad in [None, 1, b"keep"]:
            with self.subTest(policy=bad):
                with self.assertRaises(TypeError):
                    should_yield(0.5, bad)
