# neo_eval_ppl_check（U9049）の試験。標準ライブラリの unittest だけを使う。
# {"責務":{"module":"困惑度の上限検査、境界値、型エラーを試験する"}}
import unittest

from neo_eval_ppl_check import neo_eval_ppl_check


class NeoEvalPplCheckTest(unittest.TestCase):
    # {"責務":{"NeoEvalPplCheckTest":"上限検査の結果と拒否する入力を試験する"}}

    # 試験名: 上限以下なら ok
    def test_ok_when_under_limit(self):
        self.assertEqual(neo_eval_ppl_check(10.0, 20.0), {"ok": True, "problems": []})

    # 試験名: 上限ちょうどは ok（境界）
    def test_ok_when_equal_to_limit(self):
        self.assertEqual(neo_eval_ppl_check(20.0, 20.0), {"ok": True, "problems": []})

    # 試験名: 上限を超えたら「困惑度が高い」
    def test_problem_when_over_limit(self):
        self.assertEqual(
            neo_eval_ppl_check(20.5, 20.0),
            {"ok": False, "problems": ["困惑度が高い"]},
        )

    # 試験名: 範囲外の値は ValueError
    def test_rejects_out_of_range(self):
        with self.assertRaises(ValueError):
            neo_eval_ppl_check(0.0, 20.0)
        with self.assertRaises(ValueError):
            neo_eval_ppl_check(5.0, 0.5)

    # 試験名: float 以外は TypeError
    def test_rejects_wrong_type(self):
        with self.assertRaises(TypeError):
            neo_eval_ppl_check(5, 20.0)
        with self.assertRaises(TypeError):
            neo_eval_ppl_check(5.0, True)


if __name__ == "__main__":
    unittest.main()
