#!/usr/bin/env python3
# パッケージの段階応答（U243）の試験。逐次の文字列を連結した結果が、通常の応答（package_run）と一致することを確かめる。
# {"責務":{"PackageStreamTest":"段階応答の連結と通常の応答の一致、誤りの拒否"},
#  "処理":["N-gram と Transformer の会話モデルを一時フォルダに作る","package_stream の連結と package_run の text を、同じ seed・温度で比べる",
#    "text 以外の種類・空の text は拒否されることを確かめる"],
#  "副作用":{"ファイル":"一時フォルダに書く（終了時に消える）"}}
import os
import tempfile
import unittest
from pathlib import Path

import ngram
import package
import trainer


class PackageStreamTest(unittest.TestCase):
    # {"責務":{"PackageStreamTest":"段階応答の試験"},"処理":["各試験は一時フォルダで行う"],"引数":[],"戻り値":[],"副作用":{"ファイル":"一時フォルダ"}}

    @classmethod
    def setUpClass(cls):
        # {"責務":{"setUpClass":"N-gram と Transformer の会話モデルを持つパッケージを一度だけ作る"},"引数":[],"戻り値":[],"副作用":{"ファイル":"一時フォルダ"}}
        cls.tmp = tempfile.TemporaryDirectory()
        root = Path(cls.tmp.name)
        corpus = root / "corpus.txt"
        corpus.write_text(("the team scored a goal\nthe player won the match\nadd salt to the hot pan\n" * 30), encoding="utf-8")
        ngram_dir = root / "conv_ngram"
        ngram.ngram_train({"dataset": str(corpus), "out_dir": str(ngram_dir), "order": 3, "k": 0.1})
        cls.neural_dir = root / "conv_neural"
        trainer.train({"arch": "transformer", "d_model": 16, "n_layer": 1, "n_head": 2, "context": 8,
                       "batch_size": 4, "lr": 0.01, "seed": 0, "device": "cpu", "method": "adamw",
                       "steps": 3, "dataset": str(corpus), "out_dir": str(cls.neural_dir)})
        cls.ngram_pkg = root / "pkg_ngram"
        package.package_build({"out_dir": str(cls.ngram_pkg), "roles": {"conversation": str(ngram_dir)}})
        cls.neural_pkg = root / "pkg_neural"
        package.package_build({"out_dir": str(cls.neural_pkg), "roles": {"conversation": str(cls.neural_dir)}})

    @classmethod
    def tearDownClass(cls):
        # {"責務":{"tearDownClass":"一時フォルダを消す"},"引数":[],"戻り値":[]}
        cls.tmp.cleanup()

    def _check_same(self, pkg, text, temperature, seed):
        # {"責務":{"_check_same":"段階応答の連結と package_run の text が同じことを確かめる"},
        #  "引数":{"pkg":"パッケージのフォルダ","text":"利用者の文","temperature":"温度","seed":"乱数の種"},"戻り値":"なし"}
        req = {"package_dir": str(pkg), "kind": "text", "text": text, "max_new_tokens": 12,
               "temperature": temperature, "seed": seed}
        whole = package.package_run(dict(req))["text"]
        pieces = list(package.package_stream(dict(req)))
        self.assertGreater(len(pieces), 0)
        self.assertEqual("".join(pieces), whole)

    def test_ngram_stream_matches_whole_reply(self):
        # N-gram の会話モデルは、段階応答を連結すると通常の応答と同じになる（温度 0 と 0.8）
        self._check_same(self.ngram_pkg, "the team", 0, 0)
        self._check_same(self.ngram_pkg, "the team", 0.8, 3)

    def test_neural_stream_matches_whole_reply(self):
        # Transformer の会話モデルも、段階応答を連結すると通常の応答と同じになる（温度 0）
        self._check_same(self.neural_pkg, "the team", 0, 0)

    def test_stream_rejects_non_text_kind_and_empty_text(self):
        # text 以外の種類と、空の text は、段階応答の前に拒否される
        with self.assertRaises(ValueError):
            next(package.package_stream({"package_dir": str(self.ngram_pkg), "kind": "image_describe", "text": "a"}))
        with self.assertRaises(ValueError):
            next(package.package_stream({"package_dir": str(self.ngram_pkg), "kind": "text", "text": "  "}))


if __name__ == "__main__":
    unittest.main()
