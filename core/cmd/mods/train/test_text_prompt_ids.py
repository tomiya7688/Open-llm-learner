#!/usr/bin/env python3
# HF の語彙の ids 成果物に、文字列の prompt で生成できることを確かめる試験（U312）。
# {"責務":{"TextPromptIdsTest":"文字列の prompt を HF の tokenizer.json で ID にして生成し、続きを文字列で返すこと。長すぎる prompt は拒否すること"},
#  "処理":["バイトの語彙に統合を足した tokenizer.json と、語彙 300 の成果物を作る","文字列の prompt で生成し、先頭が prompt の文字列になることを見る","文脈を超える prompt を拒否されることを見る"],
#  "引数":[],"戻り値":[],"副作用":{"ファイル":"一時フォルダに書く"}}
import json
import sys
import tempfile
import unittest
from pathlib import Path

import torch

sys.path.insert(0, str(Path(__file__).resolve().parent))
import trainer  # noqa: E402

CTX = 32
VOCAB_IDS = 300
CFG = {"format": "open-llm-learner.language-model", "arch": "transformer", "d_model": 16, "n_layer": 1,
       "n_head": 2, "context": CTX, "vocab_size": VOCAB_IDS, "vocab_merges": 0, "pre_tokenizer": "none",
       "tokenizer": "ids"}


def _tokenizer_json():
    # {"責務":{"_tokenizer_json":"256 のバイトの語彙に、a b と ab c の統合を足した BPE の tokenizer.json を作る"},"戻り値":{"data":"辞書"}}
    vocab = {f"<0x{b:02X}>": b for b in range(256)}
    a, b, c = "<0x61>", "<0x62>", "<0x63>"
    vocab[a + b] = 256
    vocab[a + b + c] = 257
    return {"model": {"type": "BPE", "vocab": vocab, "merges": [f"{a} {b}", f"{a + b} {c}"]}}


class TextPromptIdsTest(unittest.TestCase):
    def setUp(self):
        # {"責務":{"setUp":"一時フォルダに語彙 300 の成果物と tokenizer.json を作る"}}
        self._tmp = tempfile.TemporaryDirectory()
        self.dir = Path(self._tmp.name) / "ids"
        self.dir.mkdir()
        torch.manual_seed(0)
        model = trainer.make_model(dict(CFG))
        torch.save(model.state_dict(), self.dir / "model.pt")
        (self.dir / "config.json").write_text(json.dumps(CFG), encoding="utf-8")
        (self.dir / "tokenizer.json").write_text(json.dumps(_tokenizer_json()), encoding="utf-8")

    def tearDown(self):
        # {"責務":{"tearDown":"一時フォルダを消す"}}
        self._tmp.cleanup()

    def test_text_prompt_generates_and_returns_text(self):
        # {"責務":{"test_text_prompt_generates_and_returns_text":"文字列の prompt の続きが文字列で返り、先頭が prompt になる"}}
        res = trainer.generate({"model_dir": str(self.dir), "prompt": "abc", "max_new_tokens": 3,
                                "temperature": 0, "device": "cpu"})
        self.assertTrue(res["text"].startswith("abc"))
        self.assertEqual(res["new_tokens"], 3)
        self.assertEqual(res["text"], "abc" + res["continuation"])

    def test_too_long_prompt_is_refused(self):
        # {"責務":{"test_too_long_prompt_is_refused":"文脈より長い prompt は入力の誤りとして拒否する"}}
        with self.assertRaises(trainer.InputError):
            trainer.generate({"model_dir": str(self.dir), "prompt": "a" * (CTX + 1), "max_new_tokens": 2,
                              "device": "cpu"})


if __name__ == "__main__":
    unittest.main()
