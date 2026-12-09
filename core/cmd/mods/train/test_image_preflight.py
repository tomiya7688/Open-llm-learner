#!/usr/bin/env python3
# 画像付きデータの事前検査の試験: 正しいデータ・形・値の範囲・4 の倍数・チャネルの混在・説明の空と重複。
# {"責務":{"ImagePreflightTest":"画像付きデータの事前検査が、阻害する誤りと警告を正しく分けることを確かめる"},
#  "処理":["正しいデータが ok になることを確かめる","形・値・大きさの誤りを阻害する誤りにする","チャネルの混在と説明の空を確かめる","説明の重複を警告にする"],
#  "引数":[],"戻り値":[],"副作用":{"ファイル":"一時フォルダに書く"}}
import json
import os
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import image_preflight  # noqa: E402


def gray(h, w, v=0):
    # {"責務":{"gray":"濃淡の画像を作る"},"引数":{"h":"縦","w":"横","v":"画素の値"},"戻り値":"二次元の配列","副作用":{}}
    return [[v] * w for _ in range(h)]


def run(rows):
    # {"責務":{"run":"一時フォルダに行を書き、画像付きデータの検査を行う"},"引数":{"rows":"データの一覧"},"戻り値":"報告","副作用":{"ファイル":"一時フォルダに書く"}}
    with tempfile.TemporaryDirectory() as tmp:
        p = os.path.join(tmp, "d.json")
        with open(p, "w", encoding="utf-8") as f:
            json.dump(rows, f)
        return image_preflight.image_preflight({"dataset": p})


class ImagePreflightTest(unittest.TestCase):
    # {"責務":{"ImagePreflightTest":"画像付きデータの事前検査"},"処理":["各検査の振る舞いを確かめる"],"引数":[],"戻り値":[],"副作用":{}}

    def test_clean_gray_data_is_ok(self):
        # {"責務":{"test_clean_gray_data_is_ok":"正しい濃淡のデータが ok で、チャネル数が 1 になることを確かめる"},"処理":["4×4 の濃淡を二件検査する"],"引数":[],"戻り値":[],"副作用":{}}
        rep = run([{"pixels": gray(4, 4, 10), "text": "黒い"}, {"pixels": gray(4, 8, 200), "text": "白い"}])
        self.assertTrue(rep["ok"])
        self.assertEqual(rep["channels"], 1)

    def test_bad_shapes_and_values_are_errors(self):
        # {"責務":{"test_bad_shapes_and_values_are_errors":"4 の倍数でない大きさ・範囲外の値・矩形でない画像を阻害する誤りにすることを確かめる"},"処理":["三種類の誤りを含むデータを検査する"],"引数":[],"戻り値":[],"副作用":{}}
        rep = run([
            {"pixels": gray(3, 4), "text": "a"},
            {"pixels": gray(4, 4, 300), "text": "b"},
            {"pixels": [[0, 0], [0]], "text": "c"},
        ])
        self.assertFalse(rep["ok"])
        joined = " ".join(rep["errors"])
        self.assertIn("4 の倍数", joined)
        self.assertIn("0〜255", joined)
        self.assertIn("矩形", joined)

    def test_mixed_channels_and_empty_text_are_errors(self):
        # {"責務":{"test_mixed_channels_and_empty_text_are_errors":"濃淡と色の混在と、空の説明を阻害する誤りにすることを確かめる"},"処理":["濃淡と色を混ぜ、説明を空にする"],"引数":[],"戻り値":[],"副作用":{}}
        color = [[[0, 0, 0] for _ in range(4)] for _ in range(4)]
        rep = run([{"pixels": gray(4, 4), "text": "a"}, {"pixels": color, "text": ""}])
        self.assertFalse(rep["ok"])
        joined = " ".join(rep["errors"])
        self.assertIn("混ざって", joined)
        self.assertIn("説明（text）が空", joined)
        self.assertIsNone(rep["channels"])

    def test_duplicate_text_is_a_warning(self):
        # {"責務":{"test_duplicate_text_is_a_warning":"同じ説明の重複は警告で、ok は変わらないことを確かめる"},"処理":["同じ説明を二件入れる"],"引数":[],"戻り値":[],"副作用":{}}
        rep = run([{"pixels": gray(4, 4), "text": "同じ"}, {"pixels": gray(4, 4, 5), "text": "同じ"}])
        self.assertTrue(rep["ok"])
        self.assertEqual(rep["duplicates"], 1)
        self.assertTrue(any("同じ説明" in w for w in rep["warnings"]))

    def test_unreadable_data_is_rejected(self):
        # {"責務":{"test_unreadable_data_is_rejected":"JSON の一覧でないデータと、パスの無い要求を拒否することを確かめる"},"処理":["空の一覧を渡す","パスの無い要求を渡す"],"引数":[],"戻り値":[],"副作用":{"ファイル":"一時フォルダに書く"}}
        with self.assertRaises(ValueError):
            run([])
        with self.assertRaises(ValueError):
            image_preflight.image_preflight({})


if __name__ == "__main__":
    unittest.main()
