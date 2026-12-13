#!/usr/bin/env python3
# 文字単位の取り込み（char_split）の試験（U1310）。空文字列・日本語・絵文字・往復・一覧の回数を確かめる。
# {"責務":{"CharSplitTest":"文字単位の分割が元の文字を失わず、一覧の回数が正しいことを確かめる"},
#  "処理":["空・日本語・絵文字の例を比べる","乱数の文字列を分けて連結し、元に戻ることを見る","一覧の回数と並び順を比べる"],
#  "引数":[],"戻り値":[],"副作用":{"ファイル":"なし"}}
import random
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import char_split  # noqa: E402


class CharSplitTest(unittest.TestCase):
    # {"責務":{"CharSplitTest":"文字単位の分割・連結・一覧の既知の例と往復を確かめる"},
    #  "処理":["既知の例を比べる","乱数の入力で連結の往復を見る"],
    #  "引数":[],"戻り値":[],"副作用":{"ファイル":"なし"}}

    def test_empty_string(self):
        # 空文字列は空の列になり、連結すると空文字列に戻る
        self.assertEqual(char_split.split_chars(""), [])
        self.assertEqual(char_split.join_chars([]), "")
        self.assertEqual(char_split.char_inventory(""), [])

    def test_japanese_hiragana_and_kanji(self):
        # ひらがなと漢字は、1文字ずつに分かれる
        text = "今日は良い天気です"
        self.assertEqual(char_split.split_chars(text),
                         ["今", "日", "は", "良", "い", "天", "気", "で", "す"])

    def test_emoji_kept_as_codepoints(self):
        # 絵文字（サロゲートペアを含む）を含む文も、失わず連結すると元に戻る
        text = "こんにちは😀🎉!"
        parts = char_split.split_chars(text)
        self.assertEqual(parts[-3:], ["😀", "🎉", "!"])
        self.assertEqual(char_split.join_chars(parts), text)

    def test_unknown_characters_are_kept(self):
        # 未知の文字（記号・結合文字・制御文字）も落とさない
        text = "áb‍\t\x00ꙮ"
        parts = char_split.split_chars(text)
        self.assertEqual(len(parts), len(text))
        self.assertEqual(char_split.join_chars(parts), text)

    def test_round_trip_random(self):
        # 乱数の文字列（未知の文字・絵文字を含む）を分けて連結すると、元の文字列に戻る
        rng = random.Random(1310)
        alphabet = ["a", " ", "\n", "あ", "漢", "😀", "́", "ꙮ", "!", "\x00"]
        for _ in range(50):
            text = "".join(rng.choice(alphabet) for _ in range(rng.randint(0, 60)))
            self.assertEqual(char_split.join_chars(char_split.split_chars(text)), text)

    def test_inventory_counts(self):
        # 一覧は出現した文字と回数を返し、回数の多い順に並ぶ（同数は初出順）
        inv = char_split.char_inventory("ねこ ねこ犬😀")
        self.assertEqual(inv, [("ね", 2), ("こ", 2), (" ", 1), ("犬", 1), ("😀", 1)])
        # 回数の合計は文字数に一致する
        self.assertEqual(sum(n for _, n in inv), len("ねこ ねこ犬😀"))

    def test_inventory_sorted_desc(self):
        # 乱数の文字列でも、一覧は回数の降順で、合計が文字数に一致する
        rng = random.Random(5)
        text = "".join(rng.choice("あいう漢字😀 ") for _ in range(300))
        inv = char_split.char_inventory(text)
        counts = [n for _, n in inv]
        self.assertEqual(counts, sorted(counts, reverse=True))
        self.assertEqual(sum(counts), len(text))

    def test_type_errors(self):
        # 文字列以外は TypeError にする
        with self.assertRaises(TypeError):
            char_split.split_chars(b"abc")
        with self.assertRaises(TypeError):
            char_split.join_chars(["a", 1])
        with self.assertRaises(TypeError):
            char_split.char_inventory(None)


if __name__ == "__main__":
    unittest.main()
