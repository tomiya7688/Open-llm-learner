#!/usr/bin/env python3
# データの検査（datacheck）の試験: 三種類の形、壊れた行・重複・警告・チャネルの混在の拒否。
# {"責務":{"DataCheckTest":"学習の前のデータ検査が、件数と警告を正しく返し、壊れたデータを拒否することを確かめる"},
#  "処理":["テキストの検査を確かめる","ラベル付きの壊れた行・重複・警告を確かめる","画像と説明文の形とチャネルの混在を確かめる"],
#  "引数":[],"戻り値":[],"副作用":{"ファイル":"一時フォルダにデータを書く"}}
import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import datacheck  # noqa: E402


class DataCheckTest(unittest.TestCase):
    # {"責務":{"DataCheckTest":"データ検査の結果と拒否を確かめる"},
    #  "処理":["テキスト・ラベル付き・画像の各検査","誤りの拒否"],"引数":[],"戻り値":[],"副作用":{"ファイル":"一時フォルダ"}}

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)

    def tearDown(self):
        self.tmp.cleanup()

    def write(self, name, text):
        p = self.root / name
        p.write_text(text, encoding="utf-8")
        return str(p)

    def test_text_counts_bytes_and_lines(self):
        # 改行を含む文のバイト数と改行数が正しい
        res = datacheck.dataset_check({"kind": "text", "path": self.write("t.txt", "ab\ncd\n")})
        self.assertEqual(res["result"]["bytes"], 6)
        self.assertEqual(res["result"]["lines"], 2)
        self.assertEqual(res["result"]["distinct_bytes"], 5)

    def test_empty_text_is_refused(self):
        with self.assertRaises(ValueError):
            datacheck.dataset_check({"kind": "text", "path": self.write("e.txt", "")})

    def test_labelled_reports_bad_lines_duplicates_and_warnings(self):
        # 壊れた行（2 行目）・重複（3 行目と 4 行目）・件数が 1 のラベル（c）を報告する
        path = self.write("l.tsv", "a\tgood\nbadline\na\tgood\nb\tbad\nc\tonly one\n")
        res = datacheck.dataset_check({"kind": "labelled", "path": path})["result"]
        self.assertEqual(res["bad_lines"], [2])
        self.assertEqual(res["duplicates"], 1)
        self.assertEqual(res["labels"], {"a": 2, "b": 1, "c": 1})
        self.assertEqual(len(res["warnings"]), 2)

    def test_labelled_without_any_good_row_is_refused(self):
        with self.assertRaises(ValueError):
            datacheck.dataset_check({"kind": "labelled", "path": self.write("x.tsv", "no tab here\n")})

    def test_images_count_channels_and_reject_mixing(self):
        # 濃淡の画像は件数と channels=1、色と混ぜると拒否
        gray = [[0] * 4 for _ in range(4)]
        color = [[[0, 0, 0] for _ in range(4)] for _ in range(4)]
        ok = self.write("img.json", json.dumps([{"pixels": gray, "text": "a"}, {"pixels": gray, "text": "b"}]))
        res = datacheck.dataset_check({"kind": "images", "path": ok})["result"]
        self.assertEqual(res, {"examples": 2, "channels": 1})
        mixed = self.write("mix.json", json.dumps([{"pixels": gray, "text": "a"}, {"pixels": color, "text": "b"}]))
        with self.assertRaises(ValueError):
            datacheck.dataset_check({"kind": "images", "path": mixed})

    def test_unknown_kind_is_refused(self):
        with self.assertRaises(ValueError):
            datacheck.dataset_check({"kind": "audio", "path": self.write("a.txt", "x")})


class ImageLabelledCheckTest(unittest.TestCase):
    # {"責務":{"ImageLabelledCheckTest":"画像分類のデータ（{pixels, label}）の検査と拒否を確かめる"},
    #  "処理":["正しいデータの件数とラベル","ラベルが 1 種類のデータと、チャネルの混在を拒否する"],"引数":[],"戻り値":[],"副作用":{"ファイル":"一時フォルダ"}}

    def test_counts_labels_and_warns(self):
        import tempfile as _tf
        with _tf.TemporaryDirectory() as tmp:
            p = Path(tmp) / "img.json"
            gray = [[0] * 4 for _ in range(4)]
            p.write_text(json.dumps([{"pixels": gray, "label": "a"}, {"pixels": gray, "label": "a"}, {"pixels": gray, "label": "b"}]), encoding="utf-8")
            res = datacheck.dataset_check({"kind": "image_labelled", "path": str(p)})["result"]
            self.assertEqual(res["examples"], 3)
            self.assertEqual(res["labels"], {"a": 2, "b": 1})
            self.assertEqual(len(res["warnings"]), 1)

    def test_one_label_and_mixed_channels_are_refused(self):
        import tempfile as _tf
        gray = [[0] * 4 for _ in range(4)]
        color = [[[0, 0, 0] for _ in range(4)] for _ in range(4)]
        with _tf.TemporaryDirectory() as tmp:
            one = Path(tmp) / "one.json"
            one.write_text(json.dumps([{"pixels": gray, "label": "a"}, {"pixels": gray, "label": "a"}]), encoding="utf-8")
            with self.assertRaises(ValueError):
                datacheck.dataset_check({"kind": "image_labelled", "path": str(one)})
            mix = Path(tmp) / "mix.json"
            mix.write_text(json.dumps([{"pixels": gray, "label": "a"}, {"pixels": color, "label": "b"}]), encoding="utf-8")
            with self.assertRaises(ValueError):
                datacheck.dataset_check({"kind": "image_labelled", "path": str(mix)})


if __name__ == "__main__":
    unittest.main()
