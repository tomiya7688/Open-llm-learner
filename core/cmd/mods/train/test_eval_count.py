#!/usr/bin/env python3
# 評価の損失の計算（evaluate_loss_counted）が、末尾の位置と歩幅の端数を含めて数えることを確かめる試験（U72）。
# {"責務":{"EvalCountTest":"評価した正解の数が期待どおりで、末尾の位置が必ず含まれることを確かめる"},
#  "処理":["一様な出力を返す小さなモデルで、開始位置の数と正解の数を計算と比べる"],
#  "引数":[],"戻り値":[],"副作用":{"ファイル":"なし"}}
import math
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import torch  # noqa: E402
import trainer  # noqa: E402


class Uniform(torch.nn.Module):
    # {"責務":{"Uniform":"どの入力にも同じ（ゼロの）出力を返す、評価の試験用のモデル"}}

    def forward(self, x):
        # {"責務":{"forward":"入力の形に合わせて、語彙数のゼロの出力を返す"},"引数":{"x":"入力（B, ctx）"},"戻り値":{"logits":"（B, ctx, VOCAB）"}}
        return torch.zeros(x.shape[0], x.shape[1], trainer.VOCAB)


class EvalCountTest(unittest.TestCase):
    # {"責務":{"EvalCountTest":"評価の正解の数と損失が、データの長さと歩幅に応じて正しいことを確かめる"}}

    def test_count_includes_tail_position(self):
        # {"責務":{"test_count_includes_tail_position":"歩幅で割り切れない長さでも、末尾の位置（len-ctx-1）が含まれ、正解の数が開始位置の数×context になることを確かめる"}}
        tokens = torch.arange(50) % 256
        ctx = 8
        loss, count = trainer.evaluate_loss_counted(Uniform(), tokens, ctx, 4, "cpu")
        starts = list(range(0, 50 - ctx, ctx))
        starts.append(50 - ctx - 1)
        self.assertEqual(count, len(starts) * ctx)

    def test_uniform_loss_is_log_vocab(self):
        # {"責務":{"test_uniform_loss_is_log_vocab":"一様な出力の損失が log（語彙数）になることを確かめる"}}
        tokens = torch.arange(50) % 256
        loss, _ = trainer.evaluate_loss_counted(Uniform(), tokens, 8, 4, "cpu")
        self.assertAlmostEqual(loss, math.log(trainer.VOCAB), places=4)


if __name__ == "__main__":
    unittest.main()
