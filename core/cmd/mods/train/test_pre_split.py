#!/usr/bin/env python3
# GPT-2 形式の前処理の区切り（pre_split_chars・pre_chunks）を、既知の例と往復で確かめる試験。
# {"責務":{"PreSplitTest":"区切りが GPT-2 形式の規則どおりで、区切りの連結が元の入力と一致することを確かめる"},
#  "処理":["既知の文字列の区切りを比べる","乱数の入力で、区切りの連結が元のバイト列に戻ることを見る"],
#  "引数":[],"戻り値":[],"副作用":{"ファイル":"なし"}}
import random
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import trainer  # noqa: E402


class PreSplitTest(unittest.TestCase):
    # {"責務":{"PreSplitTest":"区切りの既知の例と、往復の一致を確かめる"},
    #  "処理":["既知の例を比べる","乱数の入力を区切り、連結して比べる"],
    #  "引数":[],"戻り値":[],"副作用":{"ファイル":"なし"}}

    def test_known_splits(self):
        # 縮約・語・数字（前の空白を含む）・記号・空白の扱いを、GPT-2 形式の規則どおりに区切る
        cases = {
            "Hello world's 123!": ["Hello", " world", "'s", " 123", "!"],
            "a  b": ["a", " ", " b"],
            "x\n\ny": ["x", "\n", "\n", "y"],
            "don't": ["don", "'t"],
        }
        for text, want in cases.items():
            self.assertEqual(trainer.pre_split_chars(text), want, text)

    def test_chunks_concatenate_to_input(self):
        # 乱数の入力（不正な UTF-8 を含む）を区切っても、連結すると元のバイト列に戻る
        rng = random.Random(7)
        alphabet = [0x20, 0x0A, 0x41, 0x62, 0x31, 0x21, 0xE7, 0x8C, 0xAB, 0xC3, 0xFF]
        for _ in range(50):
            raw = [rng.choice(alphabet) for _ in range(rng.randint(1, 60))]
            joined = [b for chunk in trainer.pre_chunks(raw, "gpt2") for b in chunk]
            self.assertEqual(joined, raw)

    def test_none_is_one_chunk(self):
        # 前処理が none の時は、一つの区切りのまま
        self.assertEqual(trainer.pre_chunks([104, 105], "none"), [[104, 105]])


if __name__ == "__main__":
    unittest.main()
