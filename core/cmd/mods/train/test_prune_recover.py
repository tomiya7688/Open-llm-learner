#!/usr/bin/env python3
# 枝刈りの後の回復（微調整）の試験。recover_steps=0 では微調整しないこと、不正な入力の拒否、戻り値の形、既存の prune の結果が変わらないことを確かめる。
# {"責務":{"PruneRecoverTest":"回復の微調整の有無・入力の拒否・戻り値の形・既存の prune の不変を確かめる"},
#  "処理":["小さな神経の成果物を一時フォルダで学習する","recover_steps=0 で損失が変わらないことを見る","不正な recover_steps・dataset の無い入力を拒否する","戻り値の 3 キーと型を見る","既存の prune と結果（重み・割合）が同じことを見る"],
#  "引数":[],"戻り値":[],"副作用":{"ファイル":"一時フォルダに書く"}}
import hashlib
import os
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import prune  # noqa: E402
import trainer  # noqa: E402

BASE = {"arch": "transformer", "d_model": 32, "n_layer": 1, "n_head": 2, "context": 8,
        "batch_size": 4, "lr": 0.01, "seed": 0, "device": "cpu", "steps": 3}


def _digest(path):
    # {"責務":{"_digest":"ファイルの sha256 を返す"},"引数":{"path":"ファイル"},"戻り値":{"sha256":"16 進"}}
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


class PruneRecoverTest(unittest.TestCase):
    # {"責務":{"PruneRecoverTest":"回復の微調整の試験"},"処理":["一時フォルダに成果物とデータを作る"],"引数":[],"戻り値":[]}

    def setUp(self):
        # {"責務":{"setUp":"一時フォルダとデータ、正本の成果物を作る"},"処理":["テキストを書く","小さく学習する"],"引数":[],"戻り値":[]}
        self._tmp = tempfile.TemporaryDirectory()
        self.root = Path(self._tmp.name)
        self.data = self.root / "d.txt"
        self.data.write_text("the cat sat on the mat. " * 40, encoding="utf-8")
        self.src = self.root / "src"
        trainer.train({**BASE, "dataset": str(self.data), "out_dir": str(self.src)})

    def tearDown(self):
        # {"責務":{"tearDown":"一時フォルダを消す"},"処理":["一時フォルダを消す"],"引数":[],"戻り値":[]}
        self._tmp.cleanup()

    def _req(self, name, **extra):
        # {"責務":{"_req":"試験用の prune の入力を作る"},"引数":{"name":"出力フォルダの名前","extra":"追加の入力"},"戻り値":{"req":"入力の辞書"}}
        return {"model_dir": str(self.src), "out_dir": str(self.root / name), "ratio": 0.5,
                "dataset": str(self.data), **extra}

    def test_zero_steps_does_not_fine_tune(self):
        # recover_steps=0 では微調整をせず、前後の損失は同じ重みで測った同じ値になる
        res = prune.recover_after_prune(self._req("p0", recover_steps=0))
        self.assertEqual(res["recover_steps"], 0)
        self.assertEqual(res["loss_before"], res["loss_after"])
        res_default = prune.recover_after_prune(self._req("pd"))
        self.assertEqual(res_default["recover_steps"], 0)
        self.assertEqual(res_default["loss_before"], res["loss_before"])

    def test_refuses_bad_recover_steps_and_missing_dataset(self):
        # 負・小数・文字列・真偽値・上限超えの recover_steps と、dataset の無い入力は拒否する
        for bad in (-1, 1.5, "2", True, None, prune.RECOVER_MAX_STEPS + 1):
            with self.subTest(recover_steps=bad), self.assertRaises(ValueError):
                prune.recover_after_prune(self._req("x", recover_steps=bad))
        with self.assertRaises(ValueError):
            prune.recover_after_prune({"model_dir": str(self.src), "out_dir": str(self.root / "y"),
                                       "ratio": 0.5, "recover_steps": 0})

    def test_return_has_three_keys_with_types(self):
        # 戻り値は loss_before・loss_after（数）と recover_steps（整数）の 3 キーを持つ
        res = prune.recover_after_prune(self._req("p2", recover_steps=2))
        self.assertEqual(set(res), {"loss_before", "loss_after", "recover_steps"})
        self.assertIsInstance(res["loss_before"], float)
        self.assertIsInstance(res["loss_after"], float)
        self.assertIsInstance(res["recover_steps"], int)
        self.assertEqual(res["recover_steps"], 2)
        for v in (res["loss_before"], res["loss_after"]):
            self.assertTrue(v == v and v > 0, v)  # 有限な正の損失（NaN でない）

    def test_existing_prune_result_is_unchanged(self):
        # 既存の prune と、recover_steps=0 の回復付きの prune で、出力の重み・割合・記録が同じになる
        plain = prune.prune(self._req("plain"))
        prune.recover_after_prune(self._req("via", recover_steps=0))
        self.assertEqual(_digest(self.root / "plain" / "model.pt"), _digest(self.root / "via" / "model.pt"))
        self.assertEqual(_digest(self.root / "plain" / "quant.json"), _digest(self.root / "via" / "quant.json"))
        self.assertAlmostEqual(plain["zero_fraction"], 0.5, delta=0.02)


if __name__ == "__main__":
    unittest.main()
