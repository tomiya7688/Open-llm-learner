# 注意の射影を LoRA の対象にした Transformer の試験。旧構造と同じ出力になること、旧の成果物を読めること、補正が注意に効くことを確かめる。
# {"責務":{"module":"AttnBlock と remap_legacy_state の正しさを、旧構造（nn.TransformerEncoder）との比較で確かめる"}}
import os
import tempfile
import unittest

import torch
import torch.nn as nn

import trainer


class OldTransformer(nn.Module):
    # {"責務":{"OldTransformer":"改修前の構造（nn.TransformerEncoder）を再現し、旧の成果物の名前と計算を作る"}}
    def __init__(self, d, layers, heads, ctx, vocab):
        super().__init__()
        self.tok = nn.Embedding(vocab, d)
        self.pos = nn.Embedding(ctx, d)
        layer = nn.TransformerEncoderLayer(d, heads, dim_feedforward=4 * d, dropout=0.0,
                                           activation="gelu", batch_first=True, norm_first=True)
        self.blocks = nn.TransformerEncoder(layer, layers, enable_nested_tensor=False)
        self.norm = nn.LayerNorm(d)
        self.head = nn.Linear(d, vocab)
        self.register_buffer("mask", nn.Transformer.generate_square_subsequent_mask(ctx), persistent=False)

    def forward(self, x):
        t = x.size(1)
        h = self.tok(x) + self.pos(torch.arange(t, device=x.device))
        h = self.blocks(h, mask=self.mask[:t, :t], is_causal=True)
        return self.head(self.norm(h))


class AttnLoraTest(unittest.TestCase):
    # {"責務":{"test_remapped_old_weights_give_the_same_logits":"旧構造の重みを読み替えた新構造が、同じ入力で同じ出力を返すことを確かめる"}}
    def test_remapped_old_weights_give_the_same_logits(self):
        torch.manual_seed(1)
        old = OldTransformer(16, 2, 2, 8, 260).eval()
        new = trainer.TransformerLM(16, 2, 2, 8, 260).eval()
        new.load_state_dict(trainer.remap_legacy_state(old.state_dict()))
        x = torch.randint(0, 260, (2, 7))
        with torch.no_grad():
            self.assertTrue(torch.allclose(old(x), new(x), atol=1e-5))

    # {"責務":{"test_remap_keeps_new_names":"今の構造の名前は、読み替えても変わらないことを確かめる"}}
    def test_remap_keeps_new_names(self):
        new = trainer.TransformerLM(16, 1, 2, 8, 260)
        state = new.state_dict()
        self.assertEqual(set(trainer.remap_legacy_state(state).keys()), set(state.keys()))

    # {"責務":{"test_attention_lora_changes_the_output":"注意の射影に LoRA の補正を入れると、出力が変わる（注意に補正が効いている）ことを確かめる"}}
    def test_attention_lora_changes_the_output(self):
        torch.manual_seed(2)
        m = trainer.TransformerLM(16, 1, 2, 8, 260).eval()
        x = torch.randint(0, 260, (1, 6))
        with torch.no_grad():
            before = m(x).clone()
        trainer.apply_lora(m, 2, "all")
        for mod in m.modules():
            if isinstance(mod, trainer.LoRALinear):
                nn.init.normal_(mod.lora_b, std=0.3)
        with torch.no_grad():
            after = m(x)
        self.assertFalse(torch.allclose(before, after, atol=1e-6))

    # {"責務":{"test_attention_lora_gets_gradients":"学習の一歩で、注意の射影の補正が更新されることを確かめる"}}
    def test_attention_lora_gets_gradients(self):
        torch.manual_seed(3)
        m = trainer.TransformerLM(16, 1, 2, 8, 260)
        trainer.apply_lora(m, 2, "all")
        x = torch.randint(0, 260, (2, 6))
        loss = nn.functional.cross_entropy(m(x).reshape(-1, 260), x.reshape(-1))
        loss.backward()
        qkv = m.blocks[0].qkv
        self.assertIsNotNone(qkv.lora_a.grad)
        self.assertGreater(float(qkv.lora_b.grad.abs().sum()), 0.0)

    # {"責務":{"test_old_artifact_loads_through_load_model":"旧構造の成果物（model.pt）を、load_model が読み替えて読めることを確かめる"}}
    def test_old_artifact_loads_through_load_model(self):
        torch.manual_seed(4)
        old = OldTransformer(16, 1, 2, 8, 256)
        with tempfile.TemporaryDirectory() as tmp:
            cfg = {"format": "open-llm-learner.language-model", "arch": "transformer", "d_model": 16,
                   "n_layer": 1, "n_head": 2, "context": 8, "vocab_size": 256, "vocab_merges": 0}
            import json
            with open(os.path.join(tmp, "config.json"), "w", encoding="utf-8") as f:
                json.dump(cfg, f)
            torch.save(old.state_dict(), os.path.join(tmp, "model.pt"))
            model, loaded, _ = trainer.load_model(tmp, "cpu")
            x = torch.randint(0, 256, (1, 5))
            with torch.no_grad():
                self.assertTrue(torch.allclose(old.eval()(x), model(x), atol=1e-5))


if __name__ == "__main__":
    unittest.main()
