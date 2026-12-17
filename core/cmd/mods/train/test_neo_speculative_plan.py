# neo_speculative_plan.plan_draft_verify の試験。正常・不正の入力を確かめる。標準ライブラリ unittest のみ。ネットワークは使わない。

import unittest

from neo_speculative_plan import plan_draft_verify


# {"責務":{"TestPlanDraftVerify":"plan_draft_verify の正常・境界・不正な入力を確かめる"},
#  "処理":["正常な計算（却下数・採択率・残す数）を確かめる","採択数が 0 と下書きの長さの境界を確かめる","範囲外と型違いの入力で例外が出ることを確かめる"]}
class TestPlanDraftVerify(unittest.TestCase):
    # 通常の値で却下数・採択率・残す数が正しい
    def test_normal_case(self):
        result = plan_draft_verify(4, 3)
        self.assertEqual(
            result,
            {"draft_len": 4, "accepted": 3, "rejected": 1, "rate": 0.75, "keep": 3},
        )

    # 採択率は小数第 4 位で四捨五入される
    def test_rate_is_rounded_to_four_decimals(self):
        result = plan_draft_verify(3, 1)
        self.assertEqual(result["rate"], 0.3333)
        self.assertIsInstance(result["rate"], float)

    # 採択が 0 個なら全部却下、残す数は 0
    def test_zero_accepted(self):
        result = plan_draft_verify(5, 0)
        self.assertEqual(result["rejected"], 5)
        self.assertEqual(result["rate"], 0.0)
        self.assertEqual(result["keep"], 0)

    # 全部採択なら却下は 0、採択率は 1.0
    def test_all_accepted(self):
        result = plan_draft_verify(2, 2)
        self.assertEqual(result["rejected"], 0)
        self.assertEqual(result["rate"], 1.0)
        self.assertEqual(result["keep"], 2)

    # 下書きが 1 個の最小の場合も計算できる
    def test_minimum_draft_length(self):
        result = plan_draft_verify(1, 1)
        self.assertEqual(result["rate"], 1.0)

    # draft_len が 0 以下なら ValueError
    def test_draft_len_below_one_raises(self):
        with self.assertRaises(ValueError):
            plan_draft_verify(0, 0)
        with self.assertRaises(ValueError):
            plan_draft_verify(-1, 0)

    # accepted が負、または draft_len を超えるなら ValueError
    def test_accepted_out_of_range_raises(self):
        with self.assertRaises(ValueError):
            plan_draft_verify(3, -1)
        with self.assertRaises(ValueError):
            plan_draft_verify(3, 4)

    # 整数でない入力、bool は TypeError
    def test_wrong_types_raise_type_error(self):
        with self.assertRaises(TypeError):
            plan_draft_verify(3.0, 1)
        with self.assertRaises(TypeError):
            plan_draft_verify(3, "1")
        with self.assertRaises(TypeError):
            plan_draft_verify(True, 1)
        with self.assertRaises(TypeError):
            plan_draft_verify(3, False)


if __name__ == "__main__":
    unittest.main()
