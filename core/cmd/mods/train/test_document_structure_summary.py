# document_structure_summary の試験。標準ライブラリの unittest だけを使う。
# {"責務":{"module":"要約辞書の形、JSON と日本語の混在、行数と文字数、空文字列と非文字列の拒否を試験する"}}
import unittest

from document_structure_summary import document_structure_summary


class DocumentStructureSummaryTest(unittest.TestCase):
    # {"責務":{"DocumentStructureSummaryTest":"document_structure_summary の正常・空・非文字列の入力を試験する"}}

    # 正常な例: 返す辞書のキーは format・brackets・language・lines・chars の五つ
    def test_returns_five_keys(self):
        result = document_structure_summary("plain text")
        self.assertEqual(set(result.keys()), {"format", "brackets", "language", "lines", "chars"})

    # 正常な例: JSON と日本語の混在。JSON は json と判定し、括弧は一致する
    def test_json_with_japanese_values(self):
        text = '{"名前": "太郎", "説明": "日本語の値です"}'
        result = document_structure_summary(text)
        self.assertEqual(result["format"], "json")
        self.assertEqual(result["brackets"]["判定"], "一致")
        self.assertEqual(result["lines"], 1)
        self.assertEqual(result["chars"], len(text))

    # 正常な例: 日本語の文と英語の行の混在。形式は plain で、行数は 2 行
    def test_japanese_and_english_lines(self):
        text = "日本語のテキストです。\nHello world\n"
        result = document_structure_summary(text)
        self.assertEqual(result["format"], "plain")
        self.assertEqual(result["language"]["family"], "mixed")
        self.assertEqual(result["lines"], 2)
        self.assertEqual(result["chars"], len(text))

    # 判断の確認: 末尾の改行は行を増やさず、途中の改行だけを数える
    def test_trailing_newline_is_not_an_extra_line(self):
        self.assertEqual(document_structure_summary("x\ny\n")["lines"], 2)
        self.assertEqual(document_structure_summary("x\ny")["lines"], 2)
        self.assertEqual(document_structure_summary("\n")["lines"], 1)

    # 壊れた例: 閉じ忘れの括弧は brackets の判定が不一致になり、形式の判定はその影響を受けない
    def test_unclosed_bracket_is_reported(self):
        result = document_structure_summary("a(b")
        self.assertEqual(result["brackets"]["判定"], "不一致")
        self.assertEqual(result["brackets"]["位置"], 1)
        self.assertEqual(result["chars"], 3)

    # 空の入力: 空文字列は ValueError を出す
    def test_empty_string_raises_value_error(self):
        with self.assertRaises(ValueError):
            document_structure_summary("")

    # 非文字列の入力: 数や None などは TypeError を出す
    def test_non_string_raises_type_error(self):
        for value in (None, 123, ["a"], b"bytes"):
            with self.subTest(value=value):
                with self.assertRaises(TypeError):
                    document_structure_summary(value)


if __name__ == "__main__":
    unittest.main()
