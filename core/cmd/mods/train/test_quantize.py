#!/usr/bin/env python3
# 量子化版（派生 Artifact）の試験（U227）。正本を残し、重みの大きさが減り、損失の差が記録され、不正な入力は拒否されることを確かめる。
# {"責務":{"QuantizeTest":"fp16・bf16 の派生を作り、正本の不変・サイズ・損失の記録・入力の拒否を確かめる"},
#  "処理":["小さな神経の成果物を一時フォルダで学習する","fp16 と bf16 の派生を作る","正本の重みの内容が変わらないことを確かめる","派生の重みが約半分になり、損失の差が記録されることを確かめる","不正な水準・同じ場所・重みの無いフォルダを拒否する"],
#  "引数":[],"戻り値":[],"副作用":{"ファイル":"一時フォルダに書く"}}
import hashlib
import json
import os
import sys
import tempfile
import unittest
from pathlib import Path

import torch

sys.path.insert(0, str(Path(__file__).resolve().parent))
import quantize  # noqa: E402
import trainer  # noqa: E402

BASE = {"arch": "transformer", "d_model": 16, "n_layer": 1, "n_head": 2, "context": 8,
        "batch_size": 4, "lr": 0.01, "seed": 0, "device": "cpu", "steps": 6}


def _digest(path):
    # {"責務":{"_digest":"ファイルの sha256 を返す"},"引数":{"path":"ファイル"},"戻り値":{"sha256":"16 進の文字列"}}
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


class QuantizeTest(unittest.TestCase):
    # {"責務":{"QuantizeTest":"量子化版の作成と拒否の試験"},"処理":["一時フォルダに小さな学習の成果物を作る"],"引数":[],"戻り値":[],"副作用":{}}

    def setUp(self):
        # {"責務":{"setUp":"一時フォルダに学習データと正本の成果物を作る"},"処理":["テキストを書く","学習する"],"引数":[],"戻り値":[],"副作用":{"ファイル":"一時フォルダ"}}
        self._tmp = tempfile.TemporaryDirectory()
        self.root = self._tmp.name
        self.data = os.path.join(self.root, "data.txt")
        Path(self.data).write_text("the cat sat on the mat. " * 40, encoding="utf-8")
        self.src = os.path.join(self.root, "src")
        trainer.train(dict(BASE, dataset=self.data, out_dir=self.src))

    def tearDown(self):
        # {"責務":{"tearDown":"一時フォルダを消す"},"処理":["一時フォルダを消す"],"引数":[],"戻り値":[],"副作用":{"ファイル":"一時フォルダを消す"}}
        self._tmp.cleanup()

    def test_fp16_keeps_source_and_halves_weights(self):
        # 正本は変わらず、派生の浮動小数点の重みが約半分になり、損失の差が記録される
        before = _digest(os.path.join(self.src, "model.pt"))
        dst = os.path.join(self.root, "fp16")
        res = quantize.quantize({"model_dir": self.src, "out_dir": dst, "level": "fp16",
                                 "dataset": self.data})
        self.assertEqual(before, _digest(os.path.join(self.src, "model.pt")))
        self.assertLess(res["bytes_after"], res["bytes_before"] * 0.6)
        state = torch.load(os.path.join(dst, "model.pt"), map_location="cpu", weights_only=True)
        floats = [t for t in state.values() if t.is_floating_point()]
        self.assertTrue(all(t.dtype == torch.float16 for t in floats))
        record = json.loads(Path(dst, "quant.json").read_text(encoding="utf-8"))
        self.assertEqual(record["format"], quantize.FORMAT)
        self.assertEqual(record["level"], "fp16")
        self.assertAlmostEqual(record["loss_delta"], res["loss_quant"] - res["loss_source"])
        self.assertLess(abs(record["loss_delta"]), 0.1)

    def test_bf16_derived_artifact_evaluates(self):
        # bf16 の派生も、そのまま評価できる（読込み時に浮動小数点へ戻る）
        dst = os.path.join(self.root, "bf16")
        quantize.quantize({"model_dir": self.src, "out_dir": dst, "level": "bf16"})
        out = trainer.evaluate({"model_dir": dst, "dataset": self.data, "device": "cpu"})
        self.assertTrue(out["loss"] > 0)

    def test_refuses_bad_inputs(self):
        # 不正な水準・正本と同じ出力先・重みの無いフォルダは拒否する
        with self.assertRaises(ValueError):
            quantize.quantize({"model_dir": self.src, "out_dir": os.path.join(self.root, "x"), "level": "int4"})
        with self.assertRaises(ValueError):
            quantize.quantize({"model_dir": self.src, "out_dir": self.src})
        empty = os.path.join(self.root, "empty")
        os.makedirs(empty)
        with self.assertRaises(ValueError):
            quantize.quantize({"model_dir": empty, "out_dir": os.path.join(self.root, "y")})



class QuantizeEdgeTest(QuantizeTest):
    # {"責務":{"QuantizeEdgeTest":"量子化の境界（水準の型・重みの形式・正本の不変）を確かめる"},"処理":["既存の正本の成果物を使う"],"引数":[],"戻り値":[]}

    def test_level_must_be_a_string_from_the_list(self):
        # 水準が文字列でない・既知でない場合は拒否する
        for bad in (None, 4, ["fp16"], "FP16"):
            with self.subTest(level=bad), self.assertRaises(ValueError):
                quantize.quantize({"model_dir": self.src, "out_dir": os.path.join(self.root, "z"), "level": bad})

    def test_weights_file_that_is_not_a_dict_is_refused(self):
        # model.pt の中身が重みの辞書でない時は拒否する（壊れた正本を派生しない）
        broken = os.path.join(self.root, "broken")
        os.makedirs(broken)
        torch.save([1, 2, 3], os.path.join(broken, "model.pt"))
        with self.assertRaises(ValueError):
            quantize.quantize({"model_dir": broken, "out_dir": os.path.join(self.root, "w")})

    def test_source_is_unchanged_after_a_derived_write(self):
        # 派生を作っても正本の model.pt の内容（sha256）は変わらない
        before = _digest(os.path.join(self.src, "model.pt"))
        quantize.quantize({"model_dir": self.src, "out_dir": os.path.join(self.root, "d16"), "level": "fp16"})
        self.assertEqual(before, _digest(os.path.join(self.src, "model.pt")))


if __name__ == "__main__":
    unittest.main()
