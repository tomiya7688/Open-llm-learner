# neo_eval_delta_text（U9043）の試験。標準ライブラリの unittest だけを使う。
# {"責務":"差の文の正常系・境界・型エラーを試験する"}
import unittest

from neo_eval_delta_text import neo_eval_delta_text


class NeoEvalDeltaTextTest(unittest.TestCase):
    # {"責務":{"NeoEvalDeltaTextTest":"neo_eval_delta_text の符号付き表示と拒否する入力を試験する"}}

    # 試験名: 正の差は「+」、負の差は「-」で小数 1 桁
    def test_sign_and_one_decimal(self):
        self.assertEqual(neo_eval_delta_text(1.5), "+1.5")
        self.assertEqual(neo_eval_delta_text(-0.3), "-0.3")

    # 試験名: 表示の桁で 0.0 になる差は「±0.0」
    def test_zero_has_plus_minus(self):
        self.assertEqual(neo_eval_delta_text(0.0), "±0.0")
        self.assertEqual(neo_eval_delta_text(0.04), "±0.0")
        self.assertEqual(neo_eval_delta_text(-0.04), "±0.0")

    # 試験名: 0.05 の境界は小数 1 桁の丸めに従う
    def test_rounding_boundary(self):
        self.assertEqual(neo_eval_delta_text(0.05), "+0.1")

    # 試験名: 無限大と非数は ValueError、型が違えば TypeError
    def test_errors(self):
        with self.assertRaises(ValueError):
            neo_eval_delta_text(float("inf"))
        with self.assertRaises(ValueError):
            neo_eval_delta_text(float("nan"))
        with self.assertRaises(TypeError):
            neo_eval_delta_text(1)
        with self.assertRaises(TypeError):
            neo_eval_delta_text(False)


if __name__ == "__main__":
    unittest.main()
