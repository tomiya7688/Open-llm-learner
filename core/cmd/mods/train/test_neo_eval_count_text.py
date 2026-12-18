# neo_eval_count_text（U9046）の試験。標準ライブラリの unittest だけを使う。
# {"責務":{"module":"件数の表示文字列、境界値、型エラーを試験する"}}
import unittest

from neo_eval_count_text import neo_eval_count_text


class NeoEvalCountTextTest(unittest.TestCase):
    # {"責務":{"NeoEvalCountTextTest":"件数の表示と拒否する入力を試験する"}}

    # 試験名: 正常系は 3 桁区切りで「件」を付ける
    def test_formats_with_separator(self):
        self.assertEqual(neo_eval_count_text(0), "0 件")
        self.assertEqual(neo_eval_count_text(1234), "1,234 件")
        self.assertEqual(neo_eval_count_text(1234567), "1,234,567 件")

    # 試験名: 負の件数は ValueError
    def test_rejects_negative(self):
        with self.assertRaises(ValueError):
            neo_eval_count_text(-1)

    # 試験名: 型違いと bool は TypeError
    def test_rejects_wrong_type(self):
        for bad in (True, 1.0, "3", None):
            with self.subTest(value=bad):
                with self.assertRaises(TypeError):
                    neo_eval_count_text(bad)


if __name__ == "__main__":
    unittest.main()
