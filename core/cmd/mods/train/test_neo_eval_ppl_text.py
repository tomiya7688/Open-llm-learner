# neo_eval_ppl_text（U9048）の試験。標準ライブラリの unittest だけを使う。
# {"責務":{"module":"困惑度の表示、境界値、型エラーを試験する"}}
import unittest

from neo_eval_ppl_text import neo_eval_ppl_text


class NeoEvalPplTextTest(unittest.TestCase):
    # {"責務":{"NeoEvalPplTextTest":"困惑度の表示と拒否する入力を試験する"}}

    # 試験名: 小数 1 桁で表示する
    def test_formats_one_decimal(self):
        self.assertEqual(neo_eval_ppl_text(12.345), "困惑度 12.3")
        self.assertEqual(neo_eval_ppl_text(5.0), "困惑度 5.0")

    # 試験名: 0 より少しでも大きければ受け付ける（境界）
    def test_accepts_small_positive(self):
        self.assertEqual(neo_eval_ppl_text(0.01), "困惑度 0.0")

    # 試験名: 0 と負の値は ValueError
    def test_rejects_zero_and_negative(self):
        for bad in (0.0, -1.5):
            with self.subTest(value=bad):
                with self.assertRaises(ValueError):
                    neo_eval_ppl_text(bad)

    # 試験名: float 以外（int・bool・str）は TypeError
    def test_rejects_wrong_type(self):
        for bad in (5, True, "5.0", None):
            with self.subTest(value=bad):
                with self.assertRaises(TypeError):
                    neo_eval_ppl_text(bad)


if __name__ == "__main__":
    unittest.main()
