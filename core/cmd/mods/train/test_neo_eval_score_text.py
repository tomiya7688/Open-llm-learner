# neo_eval_score_text（U9041）の試験。標準ライブラリの unittest だけを使う。
# {"責務":"点数の文の正常系・境界・型エラーを試験する"}
import unittest

from neo_eval_score_text import neo_eval_score_text


class NeoEvalScoreTextTest(unittest.TestCase):
    # {"責務":{"NeoEvalScoreTextTest":"neo_eval_score_text の表示と拒否する入力を試験する"}}

    # 試験名: 正常系は百分率で小数 1 桁になる
    def test_normal_values(self):
        self.assertEqual(neo_eval_score_text(0.855), "85.5 点")
        self.assertEqual(neo_eval_score_text(0.5), "50.0 点")

    # 試験名: 境界の 0.0 と 1.0 を表示できる
    def test_boundaries(self):
        self.assertEqual(neo_eval_score_text(0.0), "0.0 点")
        self.assertEqual(neo_eval_score_text(1.0), "100.0 点")

    # 試験名: 範囲外と非数は ValueError
    def test_out_of_range_raises(self):
        with self.assertRaises(ValueError):
            neo_eval_score_text(1.01)
        with self.assertRaises(ValueError):
            neo_eval_score_text(-0.01)
        with self.assertRaises(ValueError):
            neo_eval_score_text(float("nan"))

    # 試験名: float 以外（int・bool・str）は TypeError
    def test_wrong_type_raises(self):
        with self.assertRaises(TypeError):
            neo_eval_score_text(1)
        with self.assertRaises(TypeError):
            neo_eval_score_text(True)
        with self.assertRaises(TypeError):
            neo_eval_score_text("0.5")


if __name__ == "__main__":
    unittest.main()
