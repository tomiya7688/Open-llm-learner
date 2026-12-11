#!/usr/bin/env python3
# LlamaBlock の GQA（K・V の頭数を Q と分ける構造。U470）の試験。
# {"責務":{"GqaStructureTest":"n_kv_head < n_head の順伝播、既定値で従来と同じ出力、整数倍でない設定の拒否、設定の検査、GGUF の head_count_kv を確かめる"},
#  "処理":["小さな llama を作って形・重みの形を見る","既定値と明示の n_kv_head=n_head が同じ出力になるか見る","K・V を複製した多頭注意と GQA の出力が一致するか見る","不正な頭数が入力の誤りになるか見る","学習と GGUF の書き出しで head_count_kv が入るか見る"],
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

try:
    import gguf  # noqa: E402
except ImportError:  # 読み取り器が無い環境では、GGUF の項目の読み戻しだけを飛ばす
    gguf = None

D, LAYERS, HEADS, VOCAB = 16, 2, 4, 260


class GqaStructureTest(unittest.TestCase):
    # {"責務":{"make":"固定の種で小さな llama を作る"},"引数":{"kv":"K・V の頭数（None は既定）"},"戻り値":{"model":"LlamaLM"}}
    def make(self, kv=None):
        torch.manual_seed(0)
        return trainer.LlamaLM(D, LAYERS, HEADS, VOCAB, kv)

    def test_forward_with_fewer_kv_heads(self):
        # {"責務":{"test_forward_with_fewer_kv_heads":"n_kv_head < n_head でも順伝播が通り、K・V の重みが小さくなる"}}
        for kv in (1, 2):
            m = self.make(kv)
            out = m(torch.randint(0, VOCAB, (2, 6)))
            self.assertEqual(tuple(out.shape), (2, 6, VOCAB))
            self.assertEqual(tuple(m.blocks[0].k.weight.shape), (kv * (D // HEADS), D))
            self.assertEqual(tuple(m.blocks[0].v.weight.shape), (kv * (D // HEADS), D))
            self.assertEqual(tuple(m.blocks[0].q.weight.shape), (D, D))

    def test_default_equals_explicit_full_heads(self):
        # {"責務":{"test_default_equals_explicit_full_heads":"既定（None）と n_kv_head=n_head は、重みの形も出力も従来と同じ"}}
        a, b = self.make(), self.make(HEADS)
        self.assertEqual({k: tuple(v.shape) for k, v in a.state_dict().items()},
                         {k: tuple(v.shape) for k, v in b.state_dict().items()})
        b.load_state_dict(a.state_dict())  # 従来の成果物の重みがそのまま読める
        x = torch.randint(0, VOCAB, (2, 7))
        with torch.no_grad():
            self.assertTrue(torch.equal(a.eval()(x), b.eval()(x)))
        self.assertEqual(tuple(a.blocks[0].k.weight.shape), (D, D))

    def test_gqa_matches_replicated_multihead(self):
        # {"責務":{"test_gqa_matches_replicated_multihead":"GQA の出力が、K・V の重みを複製した多頭注意と一致する（HF の repeat_kv と同じ並び）"}}
        kv = 2
        gqa = self.make(kv).eval()
        full = self.make().eval()
        state = {k: v.clone() for k, v in gqa.state_dict().items()}
        for k in list(state):
            if k.endswith((".k.weight", ".v.weight")):
                state[k] = open_weights.expand_kv_rows(state[k], HEADS, kv)
        full.load_state_dict(state)
        x = torch.randint(0, VOCAB, (2, 8))
        with torch.no_grad():
            self.assertTrue(torch.allclose(gqa(x), full(x), atol=1e-5))

    def test_non_multiple_is_input_error(self):
        # {"責務":{"test_non_multiple_is_input_error":"Q の頭数が K・V の整数倍でない・0・型違いは入力の誤りにする"}}
        for bad in (3, 0, -1, 8, 1.5, True, "2"):
            with self.assertRaises(trainer.InputError, msg=repr(bad)):
                trainer.LlamaBlock(D, HEADS, bad)
            with self.assertRaises(trainer.InputError, msg=repr(bad)):
                trainer.settings({"arch": "llama", "d_model": D, "n_head": HEADS, "n_kv_head": bad})

    def test_settings_scope(self):
        # {"責務":{"test_settings_scope":"n_kv_head は llama だけ。省略時は設定に入らず、従来の config.json を変えない"}}
        with self.assertRaises(trainer.InputError):
            trainer.settings({"arch": "transformer", "d_model": D, "n_head": HEADS, "n_kv_head": 2})
        self.assertNotIn("n_kv_head", trainer.settings({"arch": "llama", "d_model": D, "n_head": HEADS}))
        self.assertEqual(trainer.settings({"arch": "llama", "d_model": D, "n_head": HEADS, "n_kv_head": 2})["n_kv_head"], 2)

    def test_train_and_export_gguf_head_count_kv(self):
        # {"責務":{"test_train_and_export_gguf_head_count_kv":"n_kv_head 付きで学習して読み戻せ、GGUF の head_count_kv が KV の頭数になる（無い成果物は頭数のまま）"}}
        import random
        rng = random.Random(0)
        words = ["".join(rng.choice("abcdefgh") for _ in range(rng.randint(2, 5))) for _ in range(60)]
        text = "".join(" ".join(rng.choice(words) for _ in range(6)) + ".\n" for _ in range(60))
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            (root / "c.txt").write_text(text, encoding="utf-8")
            for kv, expect in ((2, 2), (None, HEADS)):
                req = {"dataset": str(root / "c.txt"), "out_dir": str(root / f"o{kv}"), "arch": "llama", "d_model": D,
                       "n_head": HEADS, "n_layer": 1, "context": 16, "batch_size": 4, "steps": 3, "device": "cpu",
                       "vocab_merges": 8}
                if kv:
                    req["n_kv_head"] = kv
                trainer.train(req)
                cfg = json.loads((root / f"o{kv}" / "config.json").read_text(encoding="utf-8"))
                self.assertEqual("n_kv_head" in cfg, kv is not None)  # 既定は config.json に書かない
                model, _, _ = trainer.load_model(str(root / f"o{kv}"), "cpu")
                self.assertEqual(model.blocks[0].kv_heads, expect)
                out = root / f"{kv}.gguf"
                trainer.export_gguf({"model_dir": str(root / f"o{kv}"), "out_path": str(out)})
                if gguf is not None:
                    reader = gguf.GGUFReader(str(out))
                    self.assertEqual(int(reader.fields["llama.attention.head_count_kv"].parts[-1][0]), expect)
                    shapes = {t.name: list(t.shape) for t in reader.tensors}
                    self.assertEqual(shapes["blk.0.attn_k.weight"], [D, expect * (D // HEADS)])


if __name__ == "__main__":
    unittest.main()
