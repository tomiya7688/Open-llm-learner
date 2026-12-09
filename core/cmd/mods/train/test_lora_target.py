#!/usr/bin/env python3
# LoRA の対象（head・all）の適用と、補正の足し込みが、学習時の出力と一致することを確かめる試験。
# {"責務":{"LoraTargetTest":"全結合への LoRA の包み方の数、学習する数、補正の足し込みの同値を確かめる"},
#  "処理":["小さな Transformer に LoRA を当て、包んだ数と学習する数を見る","足し込みの前後で、評価の出力が一致することを見る"],
#  "引数":[],"戻り値":[],"副作用":{"ファイル":"なし"}}
import sys
import unittest
from pathlib import Path

import torch

sys.path.insert(0, str(Path(__file__).resolve().parent))
import trainer  # noqa: E402


class LoraTargetTest(unittest.TestCase):
    # {"責務":{"LoraTargetTest":"lora_target の head と all の包み方と、補正の足し込みを確かめる"},
    #  "処理":["固定の種で小さな Transformer を作る","head と all で包み、数と学習する数を比べる"],
    #  "引数":[],"戻り値":[],"副作用":{"ファイル":"なし"}}

    def make(self):
        torch.manual_seed(0)
        return trainer.TransformerLM(16, 2, 2, 8, 260)

    def test_head_wraps_one_layer(self):
        # head だけなら、包む層は 1 つ（出力層）
        m = self.make()
        self.assertEqual(trainer.apply_lora(m, 2, "head"), 1)

    def test_all_wraps_feedforward_and_head(self):
        # all は、各層の qkv・proj・linear1・linear2 と出力層を包む（2 層なら 2 × 4 + 1 = 9）
        m = self.make()
        self.assertEqual(trainer.apply_lora(m, 2, "all"), 9)
        trainable = [n for n, p in m.named_parameters() if p.requires_grad]
        self.assertTrue(all(("lora_" in n) for n in trainable))

    def test_merge_keeps_outputs_for_all(self):
        # 補正を足し込んだ後の評価の出力が、足し込み前の学習時の出力と一致する
        m = self.make()
        trainer.apply_lora(m, 2, "all")
        for mod in m.modules():
            if isinstance(mod, trainer.LoRALinear):
                torch.nn.init.normal_(mod.lora_b, std=0.3)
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
