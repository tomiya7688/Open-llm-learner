#!/usr/bin/env python3
# Llama 系の言語モデル（RMSNorm・RoPE・SwiGLU）の形・因果性・LoRA の対象と足し込みを確かめる試験。
# {"責務":{"LlamaTest":"llama の出力の形、未来の語が過去の予測に効かないこと、注意の四つを含む全結合への LoRA と足し込みを確かめる"},
#  "処理":["小さな llama を作り、形と因果性を見る","全結合に LoRA を当て、対象の数と足し込み後の出力を見る"],
#  "引数":[],"戻り値":[],"副作用":{"ファイル":"なし"}}
import sys
import unittest
from pathlib import Path

import torch

sys.path.insert(0, str(Path(__file__).resolve().parent))
import trainer  # noqa: E402


class LlamaTest(unittest.TestCase):
    # {"責務":{"LlamaTest":"llama の形・因果性・LoRA の対象と足し込みを確かめる"},
    #  "処理":["固定の種で小さな llama を作る","形、因果性、LoRA の包み方、足し込みを順に見る"],
    #  "引数":[],"戻り値":[],"副作用":{"ファイル":"なし"}}

    def make(self):
        torch.manual_seed(0)
        return trainer.LlamaLM(16, 2, 2, 260)

    def test_output_shape(self):
        # 出力は（batch, T, 語彙）になる
        out = self.make()(torch.randint(0, 260, (2, 6)))
        self.assertEqual(tuple(out.shape), (2, 6, 260))

    def test_is_causal(self):
        # 位置 t の出力は、位置 t より後の語に影響されない
        m = self.make().eval()
        x = torch.randint(0, 260, (1, 8))
        y = x.clone()
        y[0, 5:] = (y[0, 5:] + 7) % 260
        with torch.no_grad():
            a, b = m(x), m(y)
        self.assertTrue(torch.allclose(a[0, :5], b[0, :5], atol=1e-6))
        self.assertFalse(torch.allclose(a[0, 5:], b[0, 5:]))

    def test_rope_at_position_zero_is_identity(self):
        # 位置 0 の回転は恒等（cos=1, sin=0）
        x = torch.randn(1, 1, 1, 8)
        cos, sin = trainer.rope_angles(1, 8, "cpu")
        self.assertTrue(torch.allclose(trainer.apply_rope(x, cos, sin), x))

    def test_all_target_wraps_seven_per_block_and_head(self):
        # 全結合は、層ごとに q・k・v・o・gate・up・down の七つ。出力層を入れると 2 層で 15
        m = self.make()
        self.assertEqual(trainer.apply_lora(m, 2, "all"), 2 * 7 + 1)

    def test_merge_keeps_outputs_for_all(self):
        # 補正を足し込んだ後の評価の出力が、学習時の出力と一致する
        m = self.make()
        trainer.apply_lora(m, 2, "all")
        for mod in m.modules():
            if isinstance(mod, trainer.LoRALinear):
                torch.nn.init.normal_(mod.lora_b, std=0.2)
        x = torch.randint(0, 260, (2, 6))
        m.train()
        with torch.no_grad():
            before = m(x).clone()
        trainer.merge_lora(m)
        m.eval()
        with torch.no_grad():
            after = m(x)
        self.assertTrue(torch.allclose(before, after, atol=1e-5))


if __name__ == "__main__":
    unittest.main()
