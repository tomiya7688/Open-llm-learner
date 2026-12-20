# 段落の境界で文字数以内の塊に分ける関数（paragraph_split.split_by_paragraph）の試験。
# 短い文・段落の境界・長い段落・文の区切り・空の本文・不正な引数を確かめる。
# {"責務":{"test_paragraph_split":"split_by_paragraph の結果と、不正な引数の ValueError を確かめる"},
#  "処理":["短い文と段落の境界の結果を確かめる","長い段落を文の区切りと文字数で分けた結果を確かめる","空と空白だけの本文、不正な引数を確かめる"],
#  "引数":[],"戻り値":[],"副作用":{"ファイル":"なし"}}
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import paragraph_split  # noqa: E402

# 試験の対象の関数
split_by_paragraph = paragraph_split.split_by_paragraph


# ParagraphSplitTest
# {"責務":"段落の分割の結果と不正入力の検査を行う","処理":"各テストが本文と上限を渡し、戻り値または例外を確かめる","副作用":"なし","補足":"実行は cd core/cmd/mods/train && python3 -m unittest test_paragraph_split -q。"}
class ParagraphSplitTest(unittest.TestCase):

    # 上限以内の短い文は、一つの塊のまま返ることを確かめる。
    def test_short_text_is_one_chunk(self):
        self.assertEqual(split_by_paragraph("猫が好きです。", 100), ["猫が好きです。"])

    # 上限ちょうどの本文は分けられず、一つの塊になることを確かめる。
    def test_exact_limit_is_one_chunk(self):
        text = "あいう"
        self.assertEqual(split_by_paragraph(text, 3), ["あいう"])

    # 空行で段落が分かれ、上限以内なら段落を詰めて一つの塊にし、超えるなら段落の境界で分かれることを確かめる。
    def test_paragraph_boundary(self):
        text = "一段落目です。\n\n二段落目です。"
        self.assertEqual(split_by_paragraph(text, 100), ["一段落目です。\n\n二段落目です。"])
        self.assertEqual(split_by_paragraph(text, 8), ["一段落目です。", "二段落目です。"])

    # 空行が複数あっても段落の境界として扱い、空の段落は出さないことを確かめる。
    def test_multiple_blank_lines(self):
        text = "甲。\n\n\n\n乙。\n \n丙。"
        self.assertEqual(split_by_paragraph(text, 4), ["甲。", "乙。", "丙。"])

    # 改行の揃え（CRLF）があっても、空行を段落の境界として扱うことを確かめる。
    def test_crlf_paragraph_boundary(self):
        text = "甲。\r\n\r\n乙。"
        self.assertEqual(split_by_paragraph(text, 4), ["甲。", "乙。"])

    # 段落が上限を超える時、文の区切り（。！？と改行）で分け、上限以内に詰めることを確かめる。
    def test_long_paragraph_split_by_sentence(self):
        text = "一つ目。二つ目！三つ目？四つ目。"
        self.assertEqual(split_by_paragraph(text, 8), ["一つ目。二つ目！", "三つ目？四つ目。"])

    # 文の区切りに改行があれば、そこでも文が分かれることを確かめる。
    def test_newline_is_sentence_boundary(self):
        text = "一行目\n二行目\n三行目"
        self.assertEqual(split_by_paragraph(text, 4), ["一行目", "二行目", "三行目"])

    # 一つの文が上限を超える時、上限の文字数で切ることを確かめる。
    def test_hard_cut_long_sentence(self):
        text = "あいうえおかきくけこ"
        self.assertEqual(split_by_paragraph(text, 4), ["あいうえ", "おかきく", "けこ"])

    # 上限を超える文の端切れは、次の短い文と詰められることを確かめる。
    def test_hard_cut_remainder_is_packed(self):
        text = "あいうえおかきく。さ。"
        self.assertEqual(split_by_paragraph(text, 6), ["あいうえおか", "きく。さ。"])

    # 空の本文は空の列を返すことを確かめる。
    def test_empty_text(self):
        self.assertEqual(split_by_paragraph("", 10), [])

    # 空白と空行だけの本文は、空白だけの塊を出さず空の列を返すことを確かめる。
    def test_whitespace_only_text(self):
        self.assertEqual(split_by_paragraph(" \n\n\t \n", 10), [])

    # 各塊は前後の空白を取り、上限を超えないことを確かめる。
    def test_chunks_are_stripped_and_within_limit(self):
        text = "  甲です。  \n\n  乙です。  \n\n" + "丙" * 30
        chunks = split_by_paragraph(text, 10)
        for chunk in chunks:
            with self.subTest(chunk=chunk):
                self.assertLessEqual(len(chunk), 10)
                self.assertEqual(chunk, chunk.strip())
                self.assertTrue(chunk)

    # 分けた塊を結ぶと、空白を除いて元の本文と同じ文字になることを確かめる。
    def test_no_characters_lost(self):
        text = "一。二。三。\n\n" + "四" * 25 + "。五。"
        chunks = split_by_paragraph(text, 7)
        joined = "".join(chunks)
        self.assertEqual(joined, "".join(text.split()))

    # 文字列でない本文と、int でない・bool・1 未満の上限が ValueError になることを確かめる。
    def test_invalid_arguments(self):
        bad_calls = [
            (None, 10),
            (1, 10),
            ("猫", "10"),
            ("猫", 10.0),
            ("猫", True),
            ("猫", 0),
            ("猫", -1),
        ]
        for text, max_chars in bad_calls:
            with self.subTest(text=text, max_chars=max_chars):
                with self.assertRaises(ValueError):
                    split_by_paragraph(text, max_chars)


if __name__ == "__main__":
    unittest.main()
