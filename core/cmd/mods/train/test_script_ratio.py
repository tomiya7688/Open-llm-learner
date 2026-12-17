# script_ratio の試験。標準ライブラリの unittest だけを使う。
# {"責務":{"module":"文字種の割合の計算を、正常・壊れた・空の入力で試験する"}}
import unittest

from script_ratio import script_ratio

# 試験で使う、戻り値の六つのキー
_KEYS = {"ひらがな", "カタカナ", "漢字", "ラテン文字", "数字", "記号"}


class ScriptRatioTest(unittest.TestCase):
    # {"責務":{"ScriptRatioTest":"script_ratio の割合・戻り値の型・拒否する入力を試験する"}}

    # 試験名: 文字種ごとの割合が空白を除いて計算される
    def test_ratio_counts_each_script_without_spaces(self):
        # 「あア漢a1!」は六文字で、各文字種が一文字ずつ。空白は数えない
        result = script_ratio("あア漢a1! ")
        self.assertIsInstance(result, dict)
        self.assertEqual(set(result), _KEYS)
        for key in _KEYS:
            self.assertAlmostEqual(result[key], 1 / 6)

    # 試験名: 割合の合計は 1 になり、日本語の文は主に一つの文字種になる
    def test_ratio_sums_to_one_for_japanese(self):
        result = script_ratio("こんにちは世界")
        self.assertAlmostEqual(result["ひらがな"], 5 / 7)
        self.assertAlmostEqual(result["漢字"], 2 / 7)
        self.assertAlmostEqual(sum(result.values()), 1.0)

    # 試験名: 記号と数字が区別される（壊れた入力のような記号の多い文字列）
    def test_symbols_and_digits_are_separated(self):
        result = script_ratio("{}[]12")
        self.assertAlmostEqual(result["記号"], 4 / 6)
        self.assertAlmostEqual(result["数字"], 2 / 6)

    # 試験名: 空の文字列と空白だけの文字列は全て 0.0 になる
    def test_empty_and_blank_inputs_are_all_zero(self):
        for text in ("", "   \n\t"):
            result = script_ratio(text)
            self.assertEqual(set(result), _KEYS)
            self.assertTrue(all(value == 0.0 for value in result.values()))

    # 試験名: 文字列以外は ValueError になる
    def test_non_string_raises_value_error(self):
        with self.assertRaises(ValueError):
            script_ratio(123)


if __name__ == "__main__":
    unittest.main()
