# neo_eval_repeat_text の試験。標準ライブラリの unittest だけを使う。
# {"責務":{"module":"繰り返し回数の文の生成、範囲外と型の拒否を試験する"}}
import unittest

from neo_eval_repeat_text import neo_eval_repeat_text


class NeoEvalRepeatTextTest(unittest.TestCase):
    # {"責務":{"NeoEvalRepeatTextTest":"繰り返し回数の文の生成と拒否する入力を試験する"}}

    # 試験名: 範囲内の回数は「N 回繰り返す」の文になる
    def test_makes_sentence(self):
        self.assertEqual(neo_eval_repeat_text(1), "1 回繰り返す")
        self.assertEqual(neo_eval_repeat_text(20), "20 回繰り返す")

    # 試験名: 範囲外の回数は ValueError
    def test_rejects_out_of_range(self):
        for repeat in (0, 21):
            with self.assertRaises(ValueError):
                neo_eval_repeat_text(repeat)

    # 試験名: bool と int 以外の型は TypeError
    def test_rejects_bool_and_other_types(self):
        for value in (True, 3.0, "3", None):
            with self.assertRaises(TypeError):
                neo_eval_repeat_text(value)


if __name__ == "__main__":
    unittest.main()
