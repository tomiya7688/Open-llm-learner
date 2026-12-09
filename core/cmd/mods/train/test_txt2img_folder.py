#!/usr/bin/env python3
# txt2img の学習データをフォルダで渡す試験（U244）。名前.txt（説明文）と名前.pgm（ASCII の画像）の組を、JSON の行と同じ規則で読むことを確かめる。
# {"責務":{"Txt2imgFolderTest":"フォルダの学習データの読込みと、不正な組・PGM の拒否を確かめる"},
#  "処理":["同じ内容を、JSON の行とフォルダの組で用意し、読込んだ行が同じになることを確かめる","対応しない組・形式を拒否することを確かめる"],
#  "副作用":{"ファイル":"一時フォルダに書く（終了時に消える）"}}
import json
import os
import tempfile
import unittest
from pathlib import Path

import txt2img


def _pgm(rows):
    # {"責務":{"_pgm":"画素の二次元配列を ASCII の PGM（P2・maxval 255）の文字列にする"},"引数":{"rows":"画素"},"戻り値":"PGM の文字列"}
    h, w = len(rows), len(rows[0])
    body = "\n".join(" ".join(str(v) for v in r) for r in rows)
    return f"P2\n# 試験用の画像\n{w} {h}\n255\n{body}\n"


class Txt2imgFolderTest(unittest.TestCase):
    # {"責務":{"Txt2imgFolderTest":"フォルダの学習データの試験"},"処理":["各試験は一時フォルダで行う"],"引数":[],"戻り値":[],"副作用":{"ファイル":"一時フォルダ"}}

    def setUp(self):
        # {"責務":{"setUp":"一時フォルダを作る"},"引数":[],"戻り値":[],"副作用":{"ファイル":"一時フォルダ"}}
        self._tmp = tempfile.TemporaryDirectory()
        self.root = Path(self._tmp.name)
        self.dark = [[0, 10], [20, 30]]
        self.light = [[250, 240], [230, 220]]

    def tearDown(self):
        # {"責務":{"tearDown":"一時フォルダを消す"},"引数":[],"戻り値":[]}
        self._tmp.cleanup()

    def test_folder_rows_match_the_json_rows(self):
        # フォルダの組は、同じ内容の JSON の行と同じ行になる（名前の昇順）
        folder = self.root / "data"
        folder.mkdir()
        (folder / "b_light.txt").write_text("light\n", encoding="utf-8")
        (folder / "b_light.pgm").write_text(_pgm(self.light), encoding="utf-8")
        (folder / "a_dark.txt").write_text("dark", encoding="utf-8")
        (folder / "a_dark.pgm").write_text(_pgm(self.dark), encoding="utf-8")
        as_json = self.root / "rows.json"
        as_json.write_text(json.dumps([{"text": "dark", "pixels": self.dark}, {"text": "light", "pixels": self.light}]), encoding="utf-8")
        from_folder, shape_f = txt2img._rows(str(folder))
        from_json, shape_j = txt2img._rows(str(as_json))
        self.assertEqual(from_folder, from_json)
        self.assertEqual(shape_f, shape_j)

    def test_folder_trains_a_model(self):
        # フォルダを学習データにして、学習が終わり、モデルが保存される
        folder = self.root / "data"
        folder.mkdir()
        for name, text, img in (("a", "dark", self.dark), ("b", "light", self.light)):
            (folder / f"{name}.txt").write_text(text, encoding="utf-8")
            (folder / f"{name}.pgm").write_text(_pgm(img), encoding="utf-8")
        out = self.root / "out"
        txt2img.txt2img_train({"dataset": str(folder), "out_dir": str(out), "steps": 2, "d_model": 16,
                               "n_layer": 1, "n_head": 2})
        self.assertTrue((out / "model.pt").exists())

    def test_missing_or_bad_pairs_are_refused(self):
        # 画像の無い説明文・PGM でない画像・空のフォルダは、拒否する
        folder = self.root / "bad"
        folder.mkdir()
        (folder / "a.txt").write_text("dark", encoding="utf-8")
        with self.assertRaises(ValueError):
            txt2img._rows(str(folder))  # a.pgm が無い
        (folder / "a.pgm").write_text("P5\n2 2\n255\n", encoding="ascii")
        with self.assertRaises(ValueError):
            txt2img._rows(str(folder))  # P2 ではない
        (folder / "a.pgm").write_text("P2\n2 2\n127\n1 2 3 4\n", encoding="ascii")
        with self.assertRaises(ValueError):
            txt2img._rows(str(folder))  # maxval が 255 ではない
        empty = self.root / "empty"
        empty.mkdir()
        with self.assertRaises(ValueError):
            txt2img._rows(str(empty))


if __name__ == "__main__":
    unittest.main()
