# neo_eval_pass_check_u9042（U9042）の試験。標準ライブラリの unittest だけを使う。
# {"責務":"合格の線の検査の正常系・境界・型エラーを試験する"}
import unittest

from neo_eval_pass_check_u9042 import neo_eval_pass_check_u9042


class NeoEvalPassCheckTest(unittest.TestCase):
    # {"責務":{"NeoEvalPassCheckTest":"neo_eval_pass_check_u9042 の判定と拒否する入力を試験する"}}

    # 試験名: 合格の線より高い点数は ok
    def test_above_line_is_ok(self):
        self.assertEqual(neo_eval_pass_check_u9042(0.9, 0.8), {"ok": True, "problems": []})

    # 試験名: 合格の線と同じ点数は ok（境界を含む）
    def test_equal_line_is_ok(self):
        self.assertEqual(neo_eval_pass_check_u9042(0.8, 0.8), {"ok": True, "problems": []})

    # 試験名: 合格の線に届かない時は問題を返す
    def test_below_line_reports_problem(self):
        result = neo_eval_pass_check_u9042(0.79, 0.8)
        self.assertFalse(result["ok"])
        self.assertEqual(result["problems"], ["合格の線に届かない"])

    # 試験名: 範囲外は ValueError、型が違えば TypeError
    def test_range_and_type_errors(self):
        with self.assertRaises(ValueError):
            neo_eval_pass_check_u9042(1.5, 0.5)
        with self.assertRaises(ValueError):
            neo_eval_pass_check_u9042(0.5, -0.1)
        with self.assertRaises(TypeError):
            neo_eval_pass_check_u9042(True, 0.5)
        with self.assertRaises(TypeError):
            neo_eval_pass_check_u9042(0.5, "0.5")


if __name__ == "__main__":
    unittest.main()
