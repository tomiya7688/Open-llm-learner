# neo_eval_sample_count_check（U9045）の試験。標準ライブラリの unittest だけを使う。
# {"責務":"評価件数の検査の正常系・境界・型エラーを試験する"}
import unittest

from neo_eval_sample_count_check import neo_eval_sample_count_check


class NeoEvalSampleCountCheckTest(unittest.TestCase):
    # {"責務":{"NeoEvalSampleCountCheckTest":"neo_eval_sample_count_check の件数の判定と拒否する入力を試験する"}}

    # 試験名: 30 件ちょうどは ok（境界）
    def test_thirty_is_ok(self):
        self.assertEqual(neo_eval_sample_count_check(30), {"ok": True, "problems": []})

    # 試験名: 29 件以下は問題を返す（境界）
    def test_twenty_nine_reports_problem(self):
        result = neo_eval_sample_count_check(29)
        self.assertFalse(result["ok"])
        self.assertEqual(result["problems"], ["評価件数が少ない"])

    # 試験名: 0 件は問題、負の件数は ValueError
    def test_zero_and_negative(self):
        self.assertEqual(neo_eval_sample_count_check(0)["problems"], ["評価件数が少ない"])
        with self.assertRaises(ValueError):
            neo_eval_sample_count_check(-1)

    # 試験名: bool・float・str は TypeError
    def test_wrong_type_raises(self):
        with self.assertRaises(TypeError):
            neo_eval_sample_count_check(True)
        with self.assertRaises(TypeError):
            neo_eval_sample_count_check(30.0)
        with self.assertRaises(TypeError):
            neo_eval_sample_count_check("30")


if __name__ == "__main__":
    unittest.main()
