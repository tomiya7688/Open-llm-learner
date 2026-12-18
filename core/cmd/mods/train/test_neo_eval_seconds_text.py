# neo_eval_seconds_text の試験。標準ライブラリの unittest だけを使う。
# {"責務":{"module":"評価時間の文の生成、負や非有限の拒否、型の拒否を試験する"}}
import unittest

from neo_eval_seconds_text import neo_eval_seconds_text


class NeoEvalSecondsTextTest(unittest.TestCase):
    # {"責務":{"NeoEvalSecondsTextTest":"評価時間の文の生成と拒否する入力を試験する"}}

    # 試験名: 秒を分と秒に分けて「m 分 ss 秒」の文にする
    def test_makes_minutes_and_seconds(self):
        self.assertEqual(neo_eval_seconds_text(0.0), "0 分 00 秒")
        self.assertEqual(neo_eval_seconds_text(65.0), "1 分 05 秒")
        self.assertEqual(neo_eval_seconds_text(3600.0), "60 分 00 秒")

    # 試験名: 小数の秒は四捨五入して整数の秒にする
    def test_rounds_fraction_to_nearest_second(self):
        self.assertEqual(neo_eval_seconds_text(59.4), "0 分 59 秒")
        self.assertEqual(neo_eval_seconds_text(59.6), "1 分 00 秒")

    # 試験名: 負の値、無限大、NaN は ValueError
    def test_rejects_negative_and_non_finite(self):
        for value in (-0.5, float("inf"), float("nan")):
            with self.assertRaises(ValueError):
                neo_eval_seconds_text(value)

    # 試験名: float 以外の型は TypeError
    def test_rejects_int_bool_and_other_types(self):
        for value in (10, True, "10.0", None):
            with self.assertRaises(TypeError):
                neo_eval_seconds_text(value)


if __name__ == "__main__":
    unittest.main()
