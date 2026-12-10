#!/usr/bin/env python3
# ID の入出力（U305）を確かめる試験。語彙 300 の ids の成果物に、ID を直接渡して生成し、文字列の入力は拒否する。
# {"責務":{"TokenIdsTest":"ids の成果物は prompt_ids で生成でき、続きの ID を返すこと。文字列の入力と範囲外の ID は拒否すること"},
#  "処理":["語彙 300 の成果物を作る","prompt_ids で生成し、長さと範囲を見る","文字列の入力と範囲外の ID を拒否されることを見る"],
#  "引数":[],"戻り値":[],"副作用":{"ファイル":"一時フォルダに書く"}}
import json
import sys
import tempfile
import unittest
from pathlib import Path

import torch

sys.path.insert(0, str(Path(__file__).resolve().parent))
import trainer  # noqa: E402

VOCAB_IDS = 300
CFG = {"format": "open-llm-learner.language-model", "arch": "transformer", "d_model": 16, "n_layer": 1,
       "n_head": 2, "context": 32, "vocab_size": VOCAB_IDS, "vocab_merges": 0, "pre_tokenizer": "none",
       "tokenizer": "ids"}


class TokenIdsTest(unittest.TestCase):
    def setUp(self):
        # {"責務":{"setUp":"語彙 300 の成果物を一時フォルダに作る"}}
        self._tmp = tempfile.TemporaryDirectory()
        self.dir = Path(self._tmp.name) / "ids"
        self.dir.mkdir()
        torch.manual_seed(0)
        model = trainer.make_model(dict(CFG))
        torch.save(model.state_dict(), self.dir / "model.pt")
        (self.dir / "config.json").write_text(json.dumps(CFG), encoding="utf-8")

    def tearDown(self):
        # {"責務":{"tearDown":"一時フォルダを消す"}}
        self._tmp.cleanup()

    def test_generates_ids_and_returns_the_continuation(self):
        # {"責務":{"test_generates_ids_and_returns_the_continuation":"prompt_ids で生成すると、続きの ID を返し、語彙の範囲に収まる"}}
        res = trainer.generate({"model_dir": str(self.dir), "prompt_ids": [1, 2, 3], "max_new_tokens": 5,
                                "device": "cpu", "seed": 0})
        self.assertEqual(len(res["continuation_ids"]), 5)
        self.assertEqual(res["ids"][:3], [1, 2, 3])
        self.assertTrue(all(0 <= v < VOCAB_IDS for v in res["ids"]))

    def test_text_prompt_is_refused_for_ids_artifact(self):
        # {"責務":{"test_text_prompt_is_refused_for_ids_artifact":"ids の成果物に文字列の入力を渡すと拒否する"}}
        with self.assertRaises(trainer.InputError):
            trainer.generate({"model_dir": str(self.dir), "prompt": "abc", "max_new_tokens": 2, "device": "cpu"})

    def test_out_of_range_ids_are_refused(self):
        # {"責務":{"test_out_of_range_ids_are_refused":"語彙の範囲外の ID を拒否する"}}
        with self.assertRaises(trainer.InputError):
            trainer.generate({"model_dir": str(self.dir), "prompt_ids": [VOCAB_IDS], "max_new_tokens": 2,
                              "device": "cpu"})


if __name__ == "__main__":
    unittest.main()
