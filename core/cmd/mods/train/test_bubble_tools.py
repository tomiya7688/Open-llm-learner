# 縦書きの吹き出し（U2703）の試験。標準ライブラリの unittest だけを使う。
# {"責務":{"module":"列の分け方・改行・行頭禁則・空の台詞・不正入力を確かめる"},
#  "処理":["高さで列に分ける境界を確かめる","改行の強制区切りと空の行を確かめる","行頭禁則の文字を直前の列に寄せることを確かめる","text と rows の不正入力が ValueError になることを確かめる"],
#  "引数":{},"戻り値":{},"副作用":{"ファイル":"なし","ネットワーク":"なし"}}
import unittest

import bubble_tools as bt


# {"責務":{"BubbleToolsTest":"layout_vertical の列の配置・禁則・不正入力の拒否を検査する unittest の試験群"}}
class BubbleToolsTest(unittest.TestCase):

    # {"責務":{"test_split_by_height":"高さ 3 で文字が 3 つずつ次の列へ移ることを確かめる"}}
    def test_split_by_height(self):
        self.assertEqual(bt.layout_vertical("あいうえおかきくけ", 3), ["あいう", "えおか", "きくけ"])

    # {"責務":{"test_exact_multiple_no_empty_column":"文字数がちょうど高さの倍数のとき、空の列が出ないことを確かめる"}}
    def test_exact_multiple_no_empty_column(self):
        self.assertEqual(bt.layout_vertical("あいうえおか", 3), ["あいう", "えおか"])

    # {"責務":{"test_shorter_than_height_one_column":"高さより短い台詞は 1 列になることを確かめる"}}
    def test_shorter_than_height_one_column(self):
        self.assertEqual(bt.layout_vertical("あい", 3), ["あい"])

    # {"責務":{"test_minimum_height_two":"高さ 2（最小）で正しく分かれることを確かめる"}}
    def test_minimum_height_two(self):
        self.assertEqual(bt.layout_vertical("あいうxy", 2), ["あい", "うx", "y"])

    # {"責務":{"test_newline_forces_break":"改行で強制的に次の列へ移ることを確かめる"}}
    def test_newline_forces_break(self):
        self.assertEqual(bt.layout_vertical("あい\nうえ", 3), ["あい", "うえ"])

    # {"責務":{"test_newline_splits_long_line_too":"改行の後の行も高さで分かれることを確かめる"}}
    def test_newline_splits_long_line_too(self):
        self.assertEqual(bt.layout_vertical("あいうえ\nかきくけこ", 3), ["あいう", "え", "かきく", "けこ"])

    # {"責務":{"test_blank_lines_make_no_column":"連続した改行（空の行）は列を作らないことを確かめる"}}
    def test_blank_lines_make_no_column(self):
        self.assertEqual(bt.layout_vertical("あ\n\nい\n", 3), ["あ", "い"])

    # {"責務":{"test_empty_text_gives_empty_list":"空の台詞は空の列の list になることを確かめる"}}
    def test_empty_text_gives_empty_list(self):
        self.assertEqual(bt.layout_vertical("", 3), [])

    # {"責務":{"test_kinsoku_head_joins_previous_column":"行頭禁則の「、」が次の列の先頭に来ず、直前の列に寄ることを確かめる"}}
    def test_kinsoku_head_joins_previous_column(self):
        # 高さ 3 で「、」が次の列の先頭になる位置。直前の列の末尾に寄り、列は 4 文字になる
        self.assertEqual(bt.layout_vertical("あいう、えお", 3), ["あいう、", "えお"])

    # {"責務":{"test_kinsoku_repeated_marks_join_previous":"連続した禁則の文字（「。」「」」）がまとめて直前の列に寄ることを確かめる"}}
    def test_kinsoku_repeated_marks_join_previous(self):
        self.assertEqual(bt.layout_vertical("あい。」う", 2), ["あい。」", "う"])

    # {"責務":{"test_kinsoku_at_line_start_stays":"行の先頭の禁則の文字は寄せる列が無いので先頭に残ることを確かめる"}}
    def test_kinsoku_at_line_start_stays(self):
        self.assertEqual(bt.layout_vertical("、あ", 3), ["、あ"])

    # {"責務":{"test_kinsoku_does_not_cross_newline":"改行の後の禁則の文字が前の行の列に寄らないことを確かめる"}}
    def test_kinsoku_does_not_cross_newline(self):
        self.assertEqual(bt.layout_vertical("あいう\n。え", 3), ["あいう", "。え"])

    # {"責務":{"test_order_is_right_to_left":"返す列の順が先頭から読む順（右から左）であることを確かめる"}}
    def test_order_is_right_to_left(self):
        cols = bt.layout_vertical("一二三四五六", 2)
        self.assertEqual(cols, ["一二", "三四", "五六"])

    # {"責務":{"test_text_must_be_str":"text が文字列でないとき ValueError になることを確かめる"}}
    def test_text_must_be_str(self):
        for bad in (None, 123, ["あ"]):
            with self.assertRaises(ValueError):
                bt.layout_vertical(bad, 3)

    # {"責務":{"test_rows_below_two_rejected":"rows が 1 以下や 0 以下のとき ValueError になることを確かめる"}}
    def test_rows_below_two_rejected(self):
        for bad in (1, 0, -3):
            with self.assertRaises(ValueError):
                bt.layout_vertical("あい", bad)

    # {"責務":{"test_rows_must_be_int":"rows が整数でないとき（bool・小数・文字）ValueError になることを確かめる"}}
    def test_rows_must_be_int(self):
        for bad in (True, 2.5, "3", None):
            with self.assertRaises(ValueError):
                bt.layout_vertical("あい", bad)


if __name__ == "__main__":
    unittest.main()
