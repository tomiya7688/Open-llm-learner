# V4130 文字列系（Markdown の目次・表の検査・読みやすさ）の空文字と記号のみの試験。外部通信はしない。
import unittest

import markdown_table_check as mt
import markdown_toc as mk
import readability as rd


# {"責務":{"TextBoundaryTest":"目次・表の検査・読みやすさの関数が空文字と記号のみの入力を正しく扱うことを確かめる"}}
class TextBoundaryTest(unittest.TestCase):
    # {"責務":{"test_toc_empty_input":"空文字の Markdown は見出しなしの空の目次になることを確かめる"},
    #  "処理":["空文字と空白だけの文字列で、一覧が空、目次の文字列が空になることを確かめる"],"引数":{},"戻り値":[]}
    def test_toc_empty_input(self):
        self.assertEqual(mk.build_toc(""), ([], ""))
        self.assertEqual(mk.build_toc("   \n\n"), ([], ""))

    # {"責務":{"test_toc_empty_heading_skipped":"見出しの文字が空の行（# だけ）は目次に入らないことを確かめる"},
    #  "処理":["# だけの行と #  の後に空白だけの行を入れ、一覧が空になることを確かめる"],"引数":{},"戻り値":[]}
    def test_toc_empty_heading_skipped(self):
        entries, toc = mk.build_toc("#\n#   \n")
        self.assertEqual(entries, [])
        self.assertEqual(toc, "")

    # {"責務":{"test_toc_symbol_only_title":"記号だけの見出しは見出しとして残り、アンカーは空になることを確かめる"},
    #  "処理":["見出し「！！！」を一つ読み、level・title・空の anchor を確かめる"],"引数":{},"戻り値":[]}
    def test_toc_symbol_only_title(self):
        entries, _ = mk.build_toc("# ！！！")
        self.assertEqual(entries, [{"level": 1, "title": "！！！", "anchor": ""}])

    # {"責務":{"test_make_anchor_empty_and_symbols":"空文字と記号だけの見出しから、空のアンカーを作ることを確かめる"},
    #  "処理":["空文字、記号だけの文字列（!?。、）、空白だけの文字列でアンカーが空になることを確かめる"],"引数":{},"戻り値":[]}
    def test_make_anchor_empty_and_symbols(self):
        self.assertEqual(mk.make_anchor(""), "")
        self.assertEqual(mk.make_anchor("!?。、"), "")
        self.assertEqual(mk.make_anchor("   "), "")

    # {"責務":{"test_table_empty_and_symbol_only":"空文字・記号だけの行は表として数えず、問題を返さないことを確かめる"},
    #  "処理":["空文字、| だけ、区切り行だけの入力で問題が空の list になることを確かめる"],"引数":{},"戻り値":[]}
    def test_table_empty_and_symbol_only(self):
        self.assertEqual(mt.check_markdown_tables(""), [])
        self.assertEqual(mt.check_markdown_tables("|"), [])
        self.assertEqual(mt.check_markdown_tables("|-|"), [])

    # {"責務":{"test_table_symbol_only_column_mismatch":"記号だけの表で列数が食い違う行を、行番号つきで見つけることを確かめる"},
    #  "処理":["ヘッダー | の 1 列に対し 3 行目 ||| の 2 列を問題として返すことを確かめる"],"引数":{},"戻り値":[]}
    def test_table_symbol_only_column_mismatch(self):
        got = mt.check_markdown_tables("|\n|-|\n|||")
        self.assertEqual(got, [{"line": 3, "expected": 1, "actual": 2}])

    # {"責務":{"test_readability_empty_input":"空文字と空白だけの文章は、すべての指標を 0 として返すことを確かめる"},
    #  "処理":["空文字と空白だけの文字列で文の数 0、平均 0.0、割合 0.0 を確かめる"],"引数":{},"戻り値":[]}
    def test_readability_empty_input(self):
        zero = {"sentences": 0, "avg_chars": 0.0, "max_chars": 0, "kanji_ratio": 0.0, "katakana_ratio": 0.0}
        self.assertEqual(rd.readability_stats(""), zero)
        self.assertEqual(rd.readability_stats(" \n\t "), zero)

    # {"責務":{"test_readability_only_sentence_marks":"句点だけの文章は文として数えず、割合を 0.0 にすることを確かめる"},
    #  "処理":["。。。 で文の数 0、漢字・カタカナの割合 0.0 を確かめる"],"引数":{},"戻り値":[]}
    def test_readability_only_sentence_marks(self):
        got = rd.readability_stats("。。。")
        self.assertEqual(got["sentences"], 0)
        self.assertEqual(got["kanji_ratio"], 0.0)
        self.assertEqual(got["katakana_ratio"], 0.0)

    # {"責務":{"test_readability_ascii_symbols_one_sentence":"記号だけの ASCII 文は一文として字数を数え、漢字・カタカナは 0 になることを確かめる"},
    #  "処理":["!!! の 3 字が一文（字数 3）、漢字とカタカナの割合が 0.0 になることを確かめる"],"引数":{},"戻り値":[]}
    def test_readability_ascii_symbols_one_sentence(self):
        got = rd.readability_stats("!!!")
        self.assertEqual(got, {"sentences": 1, "avg_chars": 3.0, "max_chars": 3, "kanji_ratio": 0.0, "katakana_ratio": 0.0})


if __name__ == "__main__":
    unittest.main()
