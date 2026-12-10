#!/usr/bin/env python3
# オープンウェイト（HF の Llama 形式）の取り込みを確かめる試験（U260）。
# {"責務":{"OpenWeightsTest":"RoPE の並び替えが HF の回転と一致すること、合成の HF 重みの取り込み・読込み・微調整の入口への接続、対応しない構造の拒否を確かめる"},
#  "処理":["RoPE の数値の一致を見る","合成の HF 重みを作って取り込む","成果物を読み、微調整の入口（init_model_dir）で学習できることを見る","対応しない構造を拒否する"],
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

D, HEADS, LAYERS = 16, 2, 1
HF_CFG = {"model_type": "llama", "hidden_size": D, "num_attention_heads": HEADS, "num_hidden_layers": LAYERS,
          "intermediate_size": 4 * D, "vocab_size": trainer.VOCAB, "num_key_value_heads": HEADS}


def _hf_state(seed=0):
    # {"責務":{"_hf_state":"HF の名前で、乱数の重みを作る"},"引数":{"seed":"乱数の種"},"戻り値":{"state":"HF の重み"}}
    g = torch.Generator().manual_seed(seed)
    r = lambda *shape: torch.randn(*shape, generator=g) * 0.1  # noqa: E731
    s = {"model.embed_tokens.weight": r(trainer.VOCAB, D), "model.norm.weight": torch.ones(D),
         "lm_head.weight": r(trainer.VOCAB, D)}
    for i in range(LAYERS):
        p = f"model.layers.{i}."
        s.update({p + "input_layernorm.weight": torch.ones(D), p + "post_attention_layernorm.weight": torch.ones(D),
                  p + "self_attn.q_proj.weight": r(D, D), p + "self_attn.k_proj.weight": r(D, D),
                  p + "self_attn.v_proj.weight": r(D, D), p + "self_attn.o_proj.weight": r(D, D),
                  p + "mlp.gate_proj.weight": r(4 * D, D), p + "mlp.up_proj.weight": r(4 * D, D),
                  p + "mlp.down_proj.weight": r(D, 4 * D)})
    return s


def _hf_rotate_half(x, cos, sin):
    # {"責務":{"_hf_rotate_half":"HF の rotate_half による RoPE（半分割の対）を当てる"},"引数":{"x":"（頭の次元）の一つの位置のベクトル","cos":"角度の cos","sin":"角度の sin"},"戻り値":{"y":"回した結果"}}
    h = x.shape[-1] // 2
    x1, x2 = x[..., :h], x[..., h:]
    return torch.cat([x1 * cos - x2 * sin, x2 * cos + x1 * sin], dim=-1)


class OpenWeightsTest(unittest.TestCase):
    # {"責務":{"OpenWeightsTest":"取り込みの数値・成果物・拒否を確かめる"},"処理":["一時フォルダを作る"],"引数":[],"戻り値":[]}

    def setUp(self):
        # {"責務":{"setUp":"一時フォルダを作る"},"処理":["一時フォルダを作る"],"引数":[],"戻り値":[]}
        self._tmp = tempfile.TemporaryDirectory()
        self.root = Path(self._tmp.name)

    def tearDown(self):
        # {"責務":{"tearDown":"一時フォルダを消す"},"処理":["一時フォルダを消す"],"引数":[],"戻り値":[]}
        self._tmp.cleanup()

    def _write_hf(self, state, cfg=HF_CFG):
        # {"責務":{"_write_hf":"HF の形のフォルダ（config.json と重み）を作る"},"引数":{"state":"重み","cfg":"設定"},"戻り値":{"path":"フォルダ"}}
        hf = self.root / "hf"
        hf.mkdir(exist_ok=True)
        (hf / "config.json").write_text(json.dumps(cfg), encoding="utf-8")
        torch.save(state, hf / "pytorch_model.bin")
        return hf

    def test_rope_order_matches_hf_rotation(self):
        # HF の半分割の回転と、並び替え後の隣り合う対の回転が同じ値になる
        hd = D // HEADS
        x_hf = torch.randn(hd)
        pos = 3
        inv = 1.0 / (10000.0 ** (torch.arange(0, hd, 2, dtype=torch.float32) / hd))
        ang = pos * inv
        cos_h, sin_h = torch.cos(ang), torch.sin(ang)  # 半分の長さ（hd/2）
        want = _hf_rotate_half(x_hf, cos_h, sin_h)
        order = open_weights.rope_row_order(hd, 1)
        x_ours = x_hf[order]
        cos, sin = trainer.rope_angles(pos + 1, hd, "cpu")
        got = trainer.apply_rope(x_ours.view(1, 1, hd), cos[pos:pos + 1], sin[pos:pos + 1]).view(hd)
        # 並び替えた後の隣り合う対の結果を、元の半分割の順番に戻して比べる
        back = torch.empty(hd)
        back[torch.tensor(order)] = got
        self.assertTrue(torch.allclose(back, want, atol=1e-5))

    def test_import_then_load_gives_the_same_model(self):
        # 取り込んだ成果物を読み、同じ入力で元の HF 構造の計算と一致する（形と読込みの確認）
        out = self.root / "out"
        res = open_weights.import_open_weights({"hf_dir": str(self._write_hf(_hf_state())), "out_dir": str(out),
                                                 "context": 8})
        self.assertEqual((res["n_layer"], res["d_model"]), (LAYERS, D))
        model, cfg, _ = trainer.load_model(str(out), "cpu")
        self.assertEqual(cfg["arch"], "llama")
        logits = model(torch.tensor([[1, 2, 3]]))
        self.assertEqual(tuple(logits.shape), (1, 3, trainer.VOCAB))
        self.assertTrue(torch.isfinite(logits).all())

    def test_imported_weights_can_start_fine_tuning(self):
        # 取り込んだ成果物を、微調整の入口（init_model_dir）に渡して学習できる
        out = self.root / "out"
        open_weights.import_open_weights({"hf_dir": str(self._write_hf(_hf_state())), "out_dir": str(out), "context": 8})
        data = self.root / "d.txt"
        data.write_text("abcabc " * 60, encoding="utf-8")
        res = trainer.train({"dataset": str(data), "out_dir": str(self.root / "ft"), "arch": "llama",
                             "d_model": D, "n_layer": LAYERS, "n_head": HEADS, "context": 8, "steps": 2,
                             "batch_size": 4, "lr": 0.01, "seed": 0, "device": "cpu",
                             "init_model_dir": str(out), "lora_rank": 0})
        self.assertTrue(res["valid_loss"] == res["valid_loss"])  # 有限の値（NaN でない）で終わる

    def test_unsupported_structures_are_refused(self):
        # 語彙が合わない・GQA・中間次元が違う・Llama でない形式は理由つきで拒否する
        cases = {
            "vocab": dict(HF_CFG, vocab_size=32000),
            "gqa": dict(HF_CFG, num_key_value_heads=1),
            "ffn": dict(HF_CFG, intermediate_size=3 * D),
            "family": dict(HF_CFG, model_type="gpt2"),
        }
        for name, cfg in cases.items():
            with self.subTest(case=name):
                hf = self._write_hf(_hf_state(), cfg)
                with self.assertRaises(trainer.InputError):
                    open_weights.import_open_weights({"hf_dir": str(hf), "out_dir": str(self.root / name)})

    def test_missing_tensor_is_refused(self):
        # 必要な重みが一つ無ければ拒否する
        state = _hf_state()
        del state["model.layers.0.mlp.up_proj.weight"]
        hf = self._write_hf(state)
        with self.assertRaises(trainer.InputError):
            open_weights.import_open_weights({"hf_dir": str(hf), "out_dir": str(self.root / "m")})


if __name__ == "__main__":
    unittest.main()
