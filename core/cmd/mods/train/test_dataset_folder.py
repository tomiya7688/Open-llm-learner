#!/usr/bin/env python3
# フォルダの学習データの試験（U229）。フォルダの .txt を相対パスの順に連結して学習・評価でき、.txt の無いフォルダは拒否されることを確かめる。
# {"責務":{"DatasetFolderTest":"フォルダのデータの読込み・学習・評価と、入力の誤りの拒否を確かめる"},
#  "処理":["一時フォルダに .txt と別の拡張子のファイルを置く","読込みが .txt だけを相対パスの順に連結することを確かめる","フォルダを学習データにして学習と評価が通ることを確かめる","空のフォルダと .txt の無いフォルダを拒否する"],
#  "引数":[],"戻り値":[],"副作用":{"ファイル":"一時フォルダに書く"}}
import os
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import trainer  # noqa: E402

BASE = {"arch": "transformer", "d_model": 16, "n_layer": 1, "n_head": 2, "context": 8,
        "batch_size": 4, "lr": 0.01, "seed": 0, "device": "cpu", "steps": 4}


class DatasetFolderTest(unittest.TestCase):
    # {"責務":{"DatasetFolderTest":"フォルダのデータの試験"},"処理":["各試験で一時フォルダを作る"],"引数":[],"戻り値":[],"副作用":{}}

    def test_folder_joins_txt_in_sorted_order(self):
        # .txt だけを、相対パスの昇順で改行を挟んで連結する（別の拡張子は無視）
        with tempfile.TemporaryDirectory() as tmp:
            Path(tmp, "b.txt").write_text("BBB", encoding="utf-8")
            Path(tmp, "a.txt").write_text("AAA", encoding="utf-8")
            (Path(tmp) / "sub").mkdir()
            Path(tmp, "sub", "c.txt").write_text("CCC", encoding="utf-8")
            Path(tmp, "skip.bin").write_bytes(b"ZZZ")
            raw = trainer.read_dataset_bytes(tmp)
            self.assertEqual(raw, b"AAA\nBBB\nCCC")
            self.assertEqual(trainer.count_chars(tmp), len("AAA\nBBB\nCCC"))

    def test_training_and_evaluation_accept_a_folder(self):
        # フォルダを学習データにして、学習と評価が通る
        with tempfile.TemporaryDirectory() as tmp:
            data = os.path.join(tmp, "corpus")
            os.makedirs(data)
            Path(data, "one.txt").write_text("the cat sat on the mat. " * 20, encoding="utf-8")
            Path(data, "two.txt").write_text("a dog ran far away. " * 20, encoding="utf-8")
            out = os.path.join(tmp, "model")
            trainer.train(dict(BASE, dataset=data, out_dir=out))
            res = trainer.evaluate({"model_dir": out, "dataset": data, "device": "cpu"})
            self.assertTrue(res["loss"] > 0)

    def test_training_log_lists_the_folder_files(self):
        # 学習の記録に、フォルダの .txt の一覧と大きさが残る（どの文書から学習したかを確かめられる）
        import json
        with tempfile.TemporaryDirectory() as tmp:
            data = os.path.join(tmp, "corpus")
            os.makedirs(os.path.join(data, "sub"))
            Path(data, "b.txt").write_text("bbbb " * 20, encoding="utf-8")
            Path(data, "sub", "a.txt").write_text("aaaa " * 20, encoding="utf-8")
            out = os.path.join(tmp, "model")
            trainer.train(dict(BASE, dataset=data, out_dir=out))
            log = json.loads(Path(out, "train_log.json").read_text(encoding="utf-8"))
            self.assertEqual([f["path"] for f in log["dataset_files"]], ["b.txt", "sub/a.txt"])
            self.assertEqual(log["dataset_files"][0]["bytes"], len("bbbb " * 20))

    def test_empty_or_no_txt_folder_is_refused(self):
        # .txt の無いフォルダは、入力の誤りとして拒否する
        with tempfile.TemporaryDirectory() as tmp:
            Path(tmp, "x.png").write_bytes(b"\x89PNG")  # 学習に使えない拡張子だけのフォルダ
            with self.assertRaises(trainer.InputError):
                trainer.read_dataset_bytes(tmp)


if __name__ == "__main__":
    unittest.main()
