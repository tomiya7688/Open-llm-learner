#!/usr/bin/env python3
# フォルダ内の文書からの学習データ作成（U3901）の試験。区間の切り方・重ね・空の本文・不正な引数を確かめる。
# {"責務":{"TextDatasetTest":"文書の区間化が上限・重ね・出典・拒否の条件を守ることを確かめる"},
#  "処理":["既知の例で区間の本文を比べる","重ねと出典・番号を確かめる","空の本文と不正な引数の ValueError を確かめる"],
#  "引数":[],"戻り値":[],"副作用":{"ファイル":"なし"}}
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import text_dataset  # noqa: E402


class TextDatasetTest(unittest.TestCase):
    # {"責務":{"TextDatasetTest":"文書の区間化の既知の例と拒否の条件を確かめる"},
    #  "処理":["既知の例の区間を比べる","出典と番号を確かめる","不正な引数で ValueError を確かめる"],
    #  "引数":[],"戻り値":[],"副作用":{"ファイル":"なし"}}

    def test_known_example_with_overlap(self):
        # 上限6字・重ね2字なら、進み幅は4字になる
        result = text_dataset.chunks_from_files(
            [{"name": "a.txt", "text": "あいうえおかきくけこ"}], 6, 2
        )
        self.assertEqual([c["text"] for c in result], ["あいうえおか", "おかきくけこ"])

    def test_source_and_index_per_file(self):
        # 出典は文書の名前、番号は文書ごとに 0 から数える
        result = text_dataset.chunks_from_files(
            [{"name": "a.txt", "text": "abcdef"}, {"name": "b.md", "text": "xyz"}], 4, 1
        )
        self.assertEqual(
            result,
            [
                {"source": "a.txt", "index": 0, "text": "abcd"},
                {"source": "a.txt", "index": 1, "text": "def"},
                {"source": "b.md", "index": 0, "text": "xyz"},
            ],
        )

    def test_short_text_is_one_chunk_without_trailing_overlap(self):
        # 上限以内なら1区間で、重ねるだけの余分な区間は作らない
        result = text_dataset.chunks_from_files([{"name": "a", "text": "abcd"}], 4, 2)
        self.assertEqual([c["text"] for c in result], ["abcd"])

    def test_empty_text_gives_no_chunks(self):
        # 空の本文は区間を作らない
        self.assertEqual(text_dataset.chunks_from_files([{"name": "a", "text": ""}]), [])

    def test_default_arguments(self):
        # 既定値は上限2000字・重ね200字
        text = "あ" * 2001
        result = text_dataset.chunks_from_files([{"name": "a", "text": text}])
        self.assertEqual(len(result), 2)
        self.assertEqual(len(result[0]["text"]), 2000)
        self.assertEqual(len(result[1]["text"]), 201)

    def test_rejects_bad_arguments(self):
        # 重ねが上限以上、負の重ね、bool の引数、空の名前、str でない本文は拒否する
        ok = [{"name": "a", "text": "abc"}]
        with self.assertRaises(ValueError):
            text_dataset.chunks_from_files(ok, 4, 4)
        with self.assertRaises(ValueError):
            text_dataset.chunks_from_files(ok, 4, -1)
        with self.assertRaises(ValueError):
            text_dataset.chunks_from_files(ok, True, 0)
        with self.assertRaises(ValueError):
            text_dataset.chunks_from_files([{"name": " ", "text": "abc"}], 4, 1)
        with self.assertRaises(ValueError):
            text_dataset.chunks_from_files([{"name": "a", "text": b"abc"}], 4, 1)
        with self.assertRaises(ValueError):
            text_dataset.chunks_from_files("abc", 4, 1)


if __name__ == "__main__":
    unittest.main()
