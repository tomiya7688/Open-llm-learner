# text_script_summary の試験。標準ライブラリの unittest だけを使う。
# {"責務":{"module":"文字種の数え方、同数の扱い、空白だけの文字列、空と非文字列の扱いを試験する"}}
import unittest

from text_script_summary import text_script_summary


class TextScriptSummaryTest(unittest.TestCase):
    # {"責務":{"TextScriptSummaryTest":"text_script_summary の正常・壊れた・空の入力を試験する"}}

    # 正常な例: 最多の文字種を選び、各文字種の数を正しく数える（空白は数えない）
    def test_counts_each_script(self):
        result = text_script_summary("東京のまち カタカナ abc")
        self.assertEqual(result["dominant"], "カタカナ")
        self.assertEqual(result["counts"], {
            "ラテン文字": 3,
            "ひらがな": 3,
            "カタカナ": 4,
            "漢字": 2,
            "その他": 0,
        })

    # 壊れた例（同数）: 同数なら固定の順で先のラテン文字を返す
    def test_tie_returns_first_in_fixed_order(self):
        result = text_script_summary("ab漢字")
        self.assertEqual(result["counts"]["ラテン文字"], 2)
        self.assertEqual(result["counts"]["漢字"], 2)
        self.assertEqual(result["dominant"], "ラテン文字")

    # 壊れた例（記号だけ）: 記号は「その他」に数える
    def test_symbols_count_as_other(self):
        result = text_script_summary("123!?")
        self.assertEqual(result["dominant"], "その他")
        self.assertEqual(result["counts"]["その他"], 5)

    # 空白だけの文字列は、数えずに dominant を None とする
    def test_whitespace_only_has_no_dominant(self):
        result = text_script_summary(" \n\u3000")
        self.assertIsNone(result["dominant"])
        self.assertEqual(sum(result["counts"].values()), 0)

    # 空の入力は ValueError
    def test_empty_input_raises_value_error(self):
        with self.assertRaises(ValueError):
            text_script_summary("")

    # 不正な型は TypeError
    def test_non_string_raises_type_error(self):
        with self.assertRaises(TypeError):
            text_script_summary(["漢字"])


if __name__ == "__main__":
    unittest.main()
