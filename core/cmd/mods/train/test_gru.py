#!/usr/bin/env python3
# GRU の言語モデルの形と、LoRA（出力層）の適用を確かめる試験。
# {"責務":{"GruTest":"GRU の出力の形と、出力層への LoRA の適用と足し込みを確かめる"},
#  "処理":["小さな GRU を作り、出力の形を見る","出力層に LoRA を当て、足し込みの前後で出力が一致することを見る"],
#  "引数":[],"戻り値":[],"副作用":{"ファイル":"なし"}}
import sys
import unittest
from pathlib import Path

import torch

sys.path.insert(0, str(Path(__file__).resolve().parent))
import trainer  # noqa: E402


class GruTest(unittest.TestCase):
    # {"責務":{"GruTest":"GRU の形と、LoRA の足し込みの同値を確かめる"},
    #  "処理":["固定の種で GRU を作る","出力の形を見る","出力層に LoRA を当てて足し込む"],
    #  "引数":[],"戻り値":[],"副作用":{"ファイル":"なし"}}

    def test_output_shape(self):
        # 出力は（batch, T, 語彙）になる
        torch.manual_seed(0)
        m = trainer.GRULM(16, 2, 260)
        out = m(torch.randint(0, 260, (3, 7)))
        self.assertEqual(tuple(out.shape), (3, 7, 260))

    def test_head_lora_merge_keeps_output(self):
        # 出力層の LoRA を足し込んだ後も、出力が学習時と一致する
        torch.manual_seed(0)
        m = trainer.GRULM(16, 1, 260)
        trainer.apply_lora(m, 2, "head")
        torch.nn.init.normal_(m.head.lora_b, std=0.3)
        x = torch.randint(0, 260, (2, 5))
        with torch.no_grad():
            before = m(x).clone()
        trainer.merge_lora(m)
        with torch.no_grad():
            after = m(x)
        self.assertTrue(torch.allclose(before, after, atol=1e-5))


if __name__ == "__main__":
    unittest.main()
