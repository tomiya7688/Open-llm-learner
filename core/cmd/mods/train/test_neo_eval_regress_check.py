# neo_eval_regress_check（U9044）の試験。標準ライブラリの unittest だけを使う。
# {"責務":"性能低下の検査の正常系・境界・型エラーを試験する"}
import unittest

from neo_eval_regress_check import neo_eval_regress_check


class NeoEvalRegressCheckTest(unittest.TestCase):
    # {"責務":{"NeoEvalRegressCheckTest":"neo_eval_regress_check の下がり幅の判定と拒否する入力を試験する"}}

    # 試験名: 上がった時や同じ時は ok
    def test_improved_or_same_is_ok(self):
        self.assertEqual(neo_eval_regress_check(0.9, 0.8), {"ok": True, "problems": []})
        self.assertEqual(neo_eval_regress_check(0.8, 0.8), {"ok": True, "problems": []})

    # 試験名: 下がり幅 0.02 ちょうどは性能が下がったとみなす（境界）
    def test_drop_of_exactly_point_zero_two_is_regress(self):
        result = neo_eval_regress_check(0.78, 0.80)
        self.assertFalse(result["ok"])
        self.assertEqual(result["problems"], ["性能が下がった"])

    # 試験名: 下がり幅 0.02 未満は ok
    def test_small_drop_is_ok(self):
        self.assertEqual(neo_eval_regress_check(0.79, 0.80), {"ok": True, "problems": []})

    # 試験名: 範囲外は ValueError、型が違えば TypeError
    def test_errors(self):
        with self.assertRaises(ValueError):
            neo_eval_regress_check(1.2, 0.5)
        with self.assertRaises(TypeError):
            neo_eval_regress_check(0.5, 1)
        with self.assertRaises(TypeError):
            neo_eval_regress_check(None, 0.5)


if __name__ == "__main__":
    unittest.main()
