# script_codepoint_range_table の試験。標準ライブラリの unittest だけを使う。
# {"責務":{"module":"範囲ごとの件数、範囲外の文字、不正な入力の拒否を試験する"}}
import unittest

from script_codepoint_range_table import script_codepoint_range_table


class ScriptCodepointRangeTableTest(unittest.TestCase):
    # {"責務":{"ScriptCodepointRangeTableTest":"script_codepoint_range_table の正常・壊れた・空の入力を試験する"}}

    # 正常な例: ASCII・ひらがな・漢字が範囲ごとに数えられる
    def test_mixed_text_counts_per_range(self):
        result = script_codepoint_range_table("abあ漢")
        self.assertEqual(
            result["ranges"],
            {"ASCII": 2, "ひらがな": 1, "CJK 統合漢字": 1},
        )

    # 正常な例: 件数の無い範囲は表に含まれない
    def test_absent_ranges_are_omitted(self):
        result = script_codepoint_range_table("ab")
        self.assertEqual(result["ranges"], {"ASCII": 2})

    # 壊れた例: 定義のどの範囲にも無い文字は「その他」に数える
    def test_unlisted_codepoint_goes_to_other(self):
        result = script_codepoint_range_table("😀")
        self.assertEqual(result["ranges"], {"その他": 1})

    # 壊れた例: 文字列でなければ TypeError
    def test_non_string_raises_type_error(self):
        with self.assertRaises(TypeError):
            script_codepoint_range_table(123)

    # 空の入力: 空の文字列は ValueError
    def test_empty_string_raises_value_error(self):
        with self.assertRaises(ValueError):
            script_codepoint_range_table("")


if __name__ == "__main__":
    unittest.main()
