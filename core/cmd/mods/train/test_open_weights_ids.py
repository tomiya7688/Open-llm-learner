#!/usr/bin/env python3
# HF の語彙を ID のまま取り込む（tokenizer=ids）を確かめる試験（U283）。
# {"責務":{"OpenWeightsIdsTest":"語彙が 256 以外の HF の重みを ids で取り込めること、既定（bytes）では拒否すること、ids の成果物を文字列の入出力に使うと拒否すること"},
#  "処理":["語彙 300 の合成 HF 重みを ids で取り込み、形と config を確かめる","既定の bytes では拒否されることを確かめる","ids の成果物を load_merges に渡すと拒否されることを確かめる"],
#  "引数":[],"戻り値":[],"副作用":{"ファイル":"一時フォルダに書く"}}
import json
import sys
import tempfile
import unittest
from pathlib import Path

import torch

sys.path.insert(0, str(Path(__file__).resolve().parent))
import open_weights  # noqa: E402
import trainer  # noqa: E402

D, HEADS, LAYERS, VOCAB = 16, 2, 1, 300


def _hf_cfg(vocab=VOCAB):
    # {"責務":{"_hf_cfg":"語彙だけ変えた HF の設定を作る"},"引数":{"vocab":"語彙の大きさ"},"戻り値":{"cfg":"HF の設定の辞書"}}
    return {"model_type": "llama", "hidden_size": D, "num_attention_heads": HEADS, "num_hidden_layers": LAYERS,
            "intermediate_size": 4 * D, "vocab_size": vocab, "num_key_value_heads": HEADS}


def _hf_state(vocab=VOCAB, seed=0):
    # {"責務":{"_hf_state":"語彙の大きさだけ変えた、乱数の HF の重みを作る"},"引数":{"vocab":"語彙","seed":"乱数の種"},"戻り値":{"state":"HF の重み"}}
    g = torch.Generator().manual_seed(seed)
    r = lambda *shape: torch.randn(*shape, generator=g) * 0.1  # noqa: E731
    s = {"model.embed_tokens.weight": r(vocab, D), "model.norm.weight": torch.ones(D),
         "lm_head.weight": r(vocab, D)}
    for i in range(LAYERS):
        p = f"model.layers.{i}."
        s.update({p + "input_layernorm.weight": torch.ones(D), p + "post_attention_layernorm.weight": torch.ones(D),
                  p + "self_attn.q_proj.weight": r(D, D), p + "self_attn.k_proj.weight": r(D, D),
                  p + "self_attn.v_proj.weight": r(D, D), p + "self_attn.o_proj.weight": r(D, D),
                  p + "mlp.gate_proj.weight": r(4 * D, D), p + "mlp.up_proj.weight": r(4 * D, D),
                  p + "mlp.down_proj.weight": r(D, 4 * D)})
    return s


class OpenWeightsIdsTest(unittest.TestCase):
    def setUp(self):
        # {"責務":{"setUp":"一時フォルダに、語彙 300 の合成 HF の成果物を置く"}}
        self._tmp = tempfile.TemporaryDirectory()
        self.root = Path(self._tmp.name)
        self.hf = self.root / "hf"
        self.hf.mkdir()
        (self.hf / "config.json").write_text(json.dumps(_hf_cfg()), encoding="utf-8")
        torch.save(_hf_state(), self.hf / "pytorch_model.bin")

    def tearDown(self):
        # {"責務":{"tearDown":"一時フォルダを消す"}}
        self._tmp.cleanup()

    def test_ids_import_keeps_the_hf_vocabulary(self):
        # {"責務":{"test_ids_import_keeps_the_hf_vocabulary":"ids で取り込むと、語彙 300 の形と ids の表示が残る"}}
        out = self.root / "out"
        open_weights.import_open_weights({"hf_dir": str(self.hf), "out_dir": str(out), "tokenizer": "ids"})
        cfg = json.loads((out / "config.json").read_text(encoding="utf-8"))
        self.assertEqual(cfg["vocab_size"], VOCAB)
        self.assertEqual(cfg["tokenizer"], "ids")
        state = torch.load(out / "model.pt", weights_only=True)
        self.assertEqual(tuple(state["tok.weight"].shape), (VOCAB, D))

    def test_default_bytes_still_refuses_other_vocabularies(self):
        # {"責務":{"test_default_bytes_still_refuses_other_vocabularies":"既定（bytes）では語彙 300 を拒否する"}}
        with self.assertRaises(trainer.InputError):
            open_weights.import_open_weights({"hf_dir": str(self.hf), "out_dir": str(self.root / "o2")})

    def test_unknown_tokenizer_and_bad_vocab_are_refused(self):
        # {"責務":{"test_unknown_tokenizer_and_bad_vocab_are_refused":"不明な tokenizer と範囲外の語彙を拒否する"}}
        with self.assertRaises(trainer.InputError):
            open_weights.import_open_weights({"hf_dir": str(self.hf), "out_dir": str(self.root / "o3"),
                                              "tokenizer": "sentencepiece"})
        with self.assertRaises(trainer.InputError):
            open_weights.check_config(_hf_cfg(vocab=1), "ids")

    def test_text_use_of_an_ids_artifact_is_refused(self):
        # {"責務":{"test_text_use_of_an_ids_artifact_is_refused":"ids の成果物を文字列の入出力（load_merges）に渡すと拒否する"}}
        out = self.root / "out4"
        open_weights.import_open_weights({"hf_dir": str(self.hf), "out_dir": str(out), "tokenizer": "ids"})
        cfg = json.loads((out / "config.json").read_text(encoding="utf-8"))
        with self.assertRaises(trainer.InputError):
            trainer.load_merges(str(out), cfg)


if __name__ == "__main__":
    unittest.main()
