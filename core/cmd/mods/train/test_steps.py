# split_steps（U1916）の試験。番号付き、段落、番号の飛び、空の入力、文字列以外の拒否を確かめる。
import unittest

from steps import split_steps


# 試験の本体。手順の分け方の各場合を確かめる。
# {"責務":{"SplitStepsTest":"split_steps の戻り値と例外を確かめる"},
#  "副作用":{"ファイル":"なし"},"エラー":{"なし":"各試験は失敗時に AssertionError を出す"}}
class SplitStepsTest(unittest.TestCase):

    # 番号付きの行（ドット、丸括弧、全角の読点）が、それぞれ一歩になることを確かめる。
    # {"責務":{"test_numbered":"番号付きの行を一歩ずつに分けられることを確かめる"},
    #  "副作用":{"ファイル":"なし"},"エラー":{"なし":"-"}}
    def test_numbered(self):
        text = "1. 水を入れる\n2) 火にかける\n3、 混ぜる"
        self.assertEqual(
            split_steps(text),
            [
                {"no": 1, "text": "水を入れる"},
                {"no": 2, "text": "火にかける"},
                {"no": 3, "text": "混ぜる"},
            ],
        )

    # 番号付きの行の続きの行が、直前の一歩に足されることを確かめる。
    # {"責務":{"test_numbered_continuation":"続きの行が直前の一歩に入ることを確かめる"},
    #  "副作用":{"ファイル":"なし"},"エラー":{"なし":"-"}}
    def test_numbered_continuation(self):
        text = "1. 材料を量る\n小さじ1杯を含む\n2. 混ぜる"
        self.assertEqual(
            split_steps(text),
            [
                {"no": 1, "text": "材料を量る\n小さじ1杯を含む"},
                {"no": 2, "text": "混ぜる"},
            ],
        )

    # 小数（3.5）は番号付きの行と見なされず、直前の一歩の続きになることを確かめる。
    # {"責務":{"test_decimal_not_a_number":"小数が番号と誤認されないことを確かめる"},
    #  "副作用":{"ファイル":"なし"},"エラー":{"なし":"-"}}
    def test_decimal_not_a_number(self):
        text = "1. 温度を3.5倍にする"
        self.assertEqual(split_steps(text), [{"no": 1, "text": "温度を3.5倍にする"}])

    # 番号が飛んでいても、書かれた番号のまま一歩になることを確かめる。
    # {"責務":{"test_numbering_gap":"番号の飛びを壊さず、書かれた番号を no にすることを確かめる"},
    #  "副作用":{"ファイル":"なし"},"エラー":{"なし":"-"}}
    def test_numbering_gap(self):
        text = "1. 一つ目\n3. 三つ目\n5. 五つ目"
        self.assertEqual(
            split_steps(text),
            [
                {"no": 1, "text": "一つ目"},
                {"no": 3, "text": "三つ目"},
                {"no": 5, "text": "五つ目"},
            ],
        )

    # 番号の無い入力が、空行で区切った段落ごとに一歩になることを確かめる。
    # {"責務":{"test_paragraphs":"段落ごとに一歩になり、no が通し番号になることを確かめる"},
    #  "副作用":{"ファイル":"なし"},"エラー":{"なし":"-"}}
    def test_paragraphs(self):
        text = "最初の段落\n二行目\n\n\n次の段落\n\n  \n最後の段落"
        self.assertEqual(
            split_steps(text),
            [
                {"no": 1, "text": "最初の段落\n二行目"},
                {"no": 2, "text": "次の段落"},
                {"no": 3, "text": "最後の段落"},
            ],
        )

    # 改行が \r\n の入力でも、番号付きの行を正しく分けることを確かめる。
    # {"責務":{"test_crlf":"CRLF の改行を正しく扱うことを確かめる"},
    #  "副作用":{"ファイル":"なし"},"エラー":{"なし":"-"}}
    def test_crlf(self):
        text = "1. 一つ目\r\n2. 二つ目\r\n"
        self.assertEqual(
            split_steps(text),
            [{"no": 1, "text": "一つ目"}, {"no": 2, "text": "二つ目"}],
        )

    # 番号付きの行より前の文章が、番号 None の前書きの一歩になることを確かめる。
    # {"責務":{"test_preamble":"番号の前の文章が前書きの一歩になることを確かめる"},
    #  "副作用":{"ファイル":"なし"},"エラー":{"なし":"-"}}
    def test_preamble(self):
        text = "準備として\n1. 手を洗う"
        self.assertEqual(
            split_steps(text),
            [
                {"no": None, "text": "準備として"},
                {"no": 1, "text": "手を洗う"},
            ],
        )

    # 空の入力と空白だけの入力が、空の一覧になることを確かめる。
    # {"責務":{"test_empty":"空の入力が空の一覧になることを確かめる"},
    #  "副作用":{"ファイル":"なし"},"エラー":{"なし":"-"}}
    def test_empty(self):
        self.assertEqual(split_steps(""), [])
        self.assertEqual(split_steps("  \n\n \t "), [])

    # 文字列以外を渡すと TypeError になることを確かめる。
    # {"責務":{"test_non_string_rejected":"文字列以外の入力を TypeError で拒否することを確かめる"},
    #  "副作用":{"ファイル":"なし"},"エラー":{"TypeError":"確かめる対象の例外"}}
    def test_non_string_rejected(self):
        for bad in (None, 1, ["1. 手順"], b"1. bytes"):
            with self.subTest(value=bad):
                with self.assertRaises(TypeError):
                    split_steps(bad)


if __name__ == "__main__":
    unittest.main()
